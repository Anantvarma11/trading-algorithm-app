import sys
import os
from datetime import datetime

# Ensure we can import from app
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from sqlmodel import Session, select, delete

from backend.app.database import engine, create_db_and_tables
from backend.app.models import Signal, PriceData
from backend.app.engine.provider import YahooFinanceProvider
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


def load_historical():
    # ... (docstring) ...
    print("Initializing Database...")
    create_db_and_tables()

    provider = YahooFinanceProvider()

    with Session(engine) as session:
        for stock in TARGET_STOCKS:
            print(f"Processing {stock}...")

            # 0. Idempotency: Clear existing data for strict consistency
            # This ensures re-running script doesn't duplicate rows
            session.exec(delete(Signal).where(Signal.stock == stock))
            session.exec(delete(PriceData).where(PriceData.stock == stock))
            session.commit()

            # 1. Fetch Data
            try:
                df = provider.get_historical_data(stock, period="5y")
            except Exception as e:
                print(f"Error fetching {stock}: {e}")
                continue

            if df.empty:
                print(f"No data for {stock}")
                continue

            # 2. Compute Indicators
            df = SignalLogic.compute_indicators(df)

            # 3. Detect Signals
            df = SignalLogic.detect_signals(df)

            # 4. Store Price Data & Signals
            price_objects = []
            signal_objects = []

            for index, row in df.iterrows():
                # index is Timestamp
                dt = index.to_pydatetime()

                # Create PriceData
                price_objects.append(
                    PriceData(
                        stock=stock,
                        date=dt,
                        open=row["Open"],
                        high=row["High"],
                        low=row["Low"],
                        close=row["Close"],
                        volume=int(row["Volume"]),
                    )
                )

                # Check for Signal
                # SignalLogic adds 'raw_signal' = 'B'/'S' or None
                if row["raw_signal"]:
                    layers = SignalLogic.determine_layers(row)
                    for layer in layers:
                        signal_objects.append(
                            Signal(
                                stock=stock,
                                timestamp=dt,
                                signal_type=row["raw_signal"],
                                condition_layer=layer,
                                price=row["Close"],
                            )
                        )

            print(
                f"Saving {len(price_objects)} prices and {len(signal_objects)} signals for {stock}..."
            )
            session.add_all(price_objects)
            session.add_all(signal_objects)
            session.commit()

    print("Historical Load Complete.")


if __name__ == "__main__":
    load_historical()
