from fastapi import FastAPI, Query, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import Session, select, func
from typing import List, Optional
from datetime import datetime, timedelta
import contextlib
import numpy as np
import os
from pathlib import Path

from backend.app.database import create_db_and_tables, get_session
from backend.app.models import Signal, PriceData
from backend.scripts.load_historical import TARGET_STOCKS


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"message": "Trading Signal Analytics Platform API", "status": "ok"}


@app.get("/stocks")
def get_stocks():
    return {"stocks": TARGET_STOCKS}


@app.get("/signals")
def get_signals(
    stock: Optional[str] = None,
    lookback_days: int = 365,
    condition_layer: str = "base",
    session: Session = Depends(get_session),
):
    query = select(Signal).where(Signal.condition_layer == condition_layer)
    if stock:
        query = query.where(Signal.stock == stock)

    # Date filter
    cutoff = datetime.now() - timedelta(days=lookback_days)
    query = query.where(Signal.timestamp >= cutoff)

    query = query.order_by(Signal.timestamp.desc())

    signals = session.exec(query).all()
    return signals


@app.get("/price-data")
def get_price_data(
    stock: str, days: int = 365, session: Session = Depends(get_session)
):
    cutoff = datetime.now() - timedelta(days=days)
    query = (
        select(PriceData)
        .where(PriceData.stock == stock)
        .where(PriceData.date >= cutoff)
        .order_by(PriceData.date.asc())
    )

    data = session.exec(query).all()
    # Adding indicators for frontend (EMAC9, SMA18, SMA30 on the fly or precomputed?)
    # Frontend asks for "Overlay: EMAC9, SMA18, SMA30"
    # The 'price_data' table only has OHLCV.
    # We should recompute indicators here or modify PriceData to store them?
    # Logic is duplicated if we recompute.
    # However, 'PriceData' is raw according to spec.
    # For MVP performance, computing on 1 year of daily returns is nearly instant (ms).
    # We will convert to DataFrame, compute, and return list.

    if not data:
        return []

    import pandas as pd
    from backend.app.engine.logic import SignalLogic

    # Convert to DF
    records = [d.model_dump() for d in data]
    df = pd.DataFrame(records)
    if not df.empty:
        df = df.set_index("date")
        df = SignalLogic.compute_indicators(df)
        df = df.reset_index()
        # Handle NaN for early rows
        df = df.replace({np.nan: None})
        df = df.replace({np.nan: None})

        return df.to_dict(orient="records")

    return []


@app.get("/rankings")
def get_rankings(
    condition_layer: str = "base", session: Session = Depends(get_session)
):
    # Dynamic Aggregation
    # Manual aggregation in Python for MVP Simplicity with SQLite

    signals = session.exec(
        select(Signal).where(Signal.condition_layer == condition_layer)
    ).all()

    ranking_map = {}
    for s in signals:
        if s.stock not in ranking_map:
            ranking_map[s.stock] = {
                "stock": s.stock,
                "buy_count": 0,
                "sell_count": 0,
                "total": 0,
            }

        ranking_map[s.stock]["total"] += 1
        if s.signal_type == "B":
            ranking_map[s.stock]["buy_count"] += 1
        else:
            ranking_map[s.stock]["sell_count"] += 1

    # Convert to list and sort
    results = list(ranking_map.values())
    results.sort(key=lambda x: x["total"], reverse=True)

    return results


@app.get("/price-history")
def get_price_history(
    stock: str,
    range: str = "1Y",
    session: Session = Depends(get_session),
):
    # Determine lookback days based on range
    range_map = {
        "3M": 90,
        "6M": 180,
        "1Y": 365,
        "3Y": 1095,
        "5Y": 1825,
        "MAX": 99999,
    }
    lookback_days = range_map.get(range, 365)

    # 1. Fetch Price Data
    cutoff = datetime.now() - timedelta(days=lookback_days)
    price_query = (
        select(PriceData)
        .where(PriceData.stock == stock)
        .where(PriceData.date >= cutoff)
        .order_by(PriceData.date.asc())
    )
    prices = session.exec(price_query).all()

    if not prices:
        return []

    # 2. Compute Indicators (Reuse SignalLogic)
    import pandas as pd
    from backend.app.engine.logic import SignalLogic

    records = [p.model_dump() for p in prices]
    df = pd.DataFrame(records)
    if df.empty:
        return []

    # SignalLogic expects "Close" (Capitalized)
    df.rename(columns={"close": "Close"}, inplace=True)

    df = df.set_index("date")
    # This reused method strictly computes EMAC9, SMA18, SMA30
    df = SignalLogic.compute_indicators(df)
    df = df.reset_index()

    # 3. Fetch Signals (Base Layer only for Chart Visuals)
    signal_query = (
        select(Signal)
        .where(Signal.stock == stock)
        .where(Signal.condition_layer == "base")
        .where(Signal.timestamp >= cutoff)
    )
    signals = session.exec(signal_query).all()

    # Map signals to dates (normalize to date string for matching)
    signal_map = {s.timestamp.date().isoformat(): s.signal_type for s in signals}

    # 4. Merge and Format
    result = []
    for _, row in df.iterrows():
        # Handle NaNs from pandas
        row = row.replace({np.nan: None})

        # Convert to UNIX timestamp (seconds)
        # Assuming row['date'] is a datetime object or similar
        dt = row["date"]
        # If it's a pandas Timestamp, it has .timestamp()
        ts = int(dt.timestamp())

        result.append(
            {
                "time": ts,
                "open": row["open"],
                "high": row["high"],
                "low": row["low"],
                "close": row["Close"],
                "ema9": row.get("EMAC9"),
                "sma18": row.get("SMA18"),
                "sma30": row.get("SMA30"),
                "signal_type": signal_map.get(dt.date().isoformat(), None),
            }
        )

    return result


# ================================
# Static File Serving (Production)
# ================================
# Determine static files path (backend/static/)
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

# Mount static files for assets (js, css, images)
if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")


# Catch-all route for SPA - must be defined AFTER all API routes
@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """Serve the React SPA for any non-API routes"""
    # Check if static directory exists (production mode)
    if not STATIC_DIR.exists():
        return {
            "message": "Frontend not built. Run in development mode or build frontend."
        }

    # Serve index.html for SPA routing
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)

    return {"error": "index.html not found"}
