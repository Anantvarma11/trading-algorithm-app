import sys
import os
import time
from datetime import datetime
from sqlmodel import select

sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.app.database import engine, Session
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


def run_live():
    """
    Script B: Live Signal Engine (Continuous).

    Responsibilities:
    1. Run in a loop (simulated interaction).
    2. Fetch continuous/latest data for TARGET_STOCKS.
    3. Compute indicators on the fly.
    4. Detect NEW signals at the latest timestamp.
    5. Store only NON-DUPLICATE signals to the DB (Stateful/Idempotent).

    [FUTURE SWAP POINT]:
    Change `provider = YahooFinanceProvider()` to use real-time MASSIVE API data source.
    """
    print("Starting Live Signal Engine...")
    provider = YahooFinanceProvider()

    while True:
        print(f"\n[{datetime.now()}] Scanning for live signals...")

        with Session(engine) as session:
            for stock in TARGET_STOCKS:
                try:
                    # Fetch slightly more than needed to ensure indicators stabilize/exist
                    # 60 days is enough for SMA30 + buffers
                    df = provider.get_historical_data(
                        stock, period="3mo"
                    )  # 3mo is safe

                    if df.empty:
                        continue

                    # Compute Logic
                    df = SignalLogic.compute_indicators(df)
                    df = SignalLogic.detect_signals(df)

                    # Look at the VERY LAST row (Latest/Live)
                    last_row = df.iloc[-1]
                    last_date = last_row.name.to_pydatetime()

                    # 1. Store Price Data if new (Basic "Track last processed" via existence)
                    # We check if we have price for this timestamp
                    existing_price = session.exec(
                        select(PriceData).where(
                            PriceData.stock == stock, PriceData.date == last_date
                        )
                    ).first()

                    if not existing_price:
                        # Add Price
                        print(f"  [+] New Candle Loaded: {stock} {last_date}")
                        price_obj = PriceData(
                            stock=stock,
                            date=last_date,
                            # ...
                        )
                        # Re-instantiate because previous code block only created object but arguments were truncated in my view
                        # I must match the exact instantiation or just insert
                        price_obj = PriceData(
                            stock=stock,
                            date=last_date,
                            open=last_row["Open"],
                            high=last_row["High"],
                            low=last_row["Low"],
                            close=last_row["Close"],
                            volume=int(last_row["Volume"]),
                        )
                        session.add(price_obj)
                        session.commit()
                    else:
                        # Optional: verbose logging
                        # print(f"  [.] No new candle for {stock}")
                        pass

                    # 2. Check for Signal
                    raw_signal = last_row.get("raw_signal")
                    if raw_signal:
                        # Check idempotency: Do we already have this signal type for this date/stock?
                        # We only check for the BASE layer existence as a proxy or check all?
                        # Safer: check if we have ANY signal for this Stock/Date/Type.
                        # If we have a 'B' stored, don't store another 'B'.

                        existing_signal = session.exec(
                            select(Signal).where(
                                Signal.stock == stock,
                                Signal.timestamp == last_date,
                                Signal.signal_type == raw_signal,
                            )
                        ).first()

                        if not existing_signal:
                            print(
                                f"⚡ NEW SIGNAL DETECTED: {stock} {raw_signal} at {last_date}"
                            )
                            layers = SignalLogic.determine_layers(last_row)

                            for layer in layers:
                                session.add(
                                    Signal(
                                        stock=stock,
                                        timestamp=last_date,
                                        signal_type=raw_signal,
                                        condition_layer=layer,
                                        price=last_row["Close"],
                                    )
                                )
                            session.commit()

                except Exception as e:
                    print(f"Error processing {stock}: {e}")

        # Sleep for 60 seconds (Live simulation)
        time.sleep(60)


if __name__ == "__main__":
    run_live()
