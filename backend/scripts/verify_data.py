from sqlmodel import Session, select
from backend.app.database import engine
from backend.app.models import PriceData, Signal
from datetime import datetime, timedelta
import pandas as pd
from backend.app.engine.logic import SignalLogic

TARGET_STOCKS = [
    "PLTR",
    "AZO",
    "RBLX",
    "META",
    "AAPL",
    "TSLA",
    "TQQQ",
    "NVDA",
    "APH",
    "CRWV",
    "CIR",
]


def verify_stock(stock: str, session: Session):
    # 1. Fetch Price Data
    prices = session.exec(
        select(PriceData).where(PriceData.stock == stock).order_by(PriceData.date.asc())
    ).all()

    if not prices:
        return {
            "Stock": stock,
            "Start": "N/A",
            "End": "N/A",
            "Days": 0,
            "Buy": 0,
            "Sell": 0,
            "Total": 0,
            "Status": "NO DATA",
            "Issues": ["No price data found"],
        }

    start_date = prices[0].date
    end_date = prices[-1].date
    days_count = len(prices)

    # Check if < 5Y (approx 1250 trading days)
    status = "PASS"
    issues = []
    if days_count < 1000:  # Loose threshold for 5Y
        status = "PARTIAL (MAX AVAIL)"

    # 2. Fetch Signals
    signals = session.exec(
        select(Signal)
        .where(Signal.stock == stock)
        .where(Signal.condition_layer == "base")
        .order_by(Signal.timestamp.asc())
    ).all()

    buy_count = len([s for s in signals if s.signal_type == "B"])
    sell_count = len([s for s in signals if s.signal_type == "S"])
    total_signals = len(signals)

    # 3. Consistency Checks
    # Duplicate check
    seen_timestamps = set()
    for s in signals:
        if s.timestamp in seen_timestamps:
            issues.append(f"Duplicate signal at {s.timestamp}")
            status = "FAIL"
        seen_timestamps.add(s.timestamp)

    # Logic Check (Re-compute to verify)
    # Convert prices to DF
    records = [p.model_dump() for p in prices]
    df = pd.DataFrame(records)
    df.rename(columns={"close": "Close"}, inplace=True)
    df = df.set_index("date")
    df = SignalLogic.compute_indicators(df)
    df = SignalLogic.detect_signals(df)

    # Compare computed signals with DB signals
    # (Simplified check: counts should match roughly, or exact timestamp match)
    # Let's check if DB signals exist in computed
    computed_signals = df[df["raw_signal"].notna()]

    if len(computed_signals) != total_signals:
        issues.append(
            f"Signal Count Mismatch: DB={total_signals}, Computed={len(computed_signals)}"
        )
        status = "FAIL"

    return {
        "Stock": stock,
        "Start": start_date.strftime("%Y-%m-%d"),
        "End": end_date.strftime("%Y-%m-%d"),
        "Days": days_count,
        "Buy": buy_count,
        "Sell": sell_count,
        "Total": total_signals,
        "Status": status,
        "Issues": issues,
    }


def main():
    print(
        f"{'Stock':<6} | {'Start Date':<10} | {'End Date':<10} | {'Days':<5} | {'Buy':<3} | {'Sell':<4} | {'Total':<5} | {'Status'}"
    )
    print("-" * 80)

    with Session(engine) as session:
        for stock in TARGET_STOCKS:
            res = verify_stock(stock, session)
            status_str = res["Status"]
            if res["Issues"]:
                status_str += f" ({len(res['Issues'])} Issues)"

            print(
                f"{res['Stock']:<6} | {res['Start']:<10} | {res['End']:<10} | {res['Days']:<5} | {res['Buy']:<3} | {res['Sell']:<4} | {res['Total']:<5} | {status_str}"
            )

            if res["Issues"]:
                for issue in res["Issues"]:
                    print(f"  [ERROR] {issue}")


if __name__ == "__main__":
    main()
