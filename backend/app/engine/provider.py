from abc import ABC, abstractmethod
import yfinance as yf
import pandas as pd
from datetime import datetime


class MarketDataProvider(ABC):
    @abstractmethod
    def get_historical_data(
        self, symbol: str, start_date: str = None, period: str = "5y"
    ) -> pd.DataFrame:
        """
        Fetch historical data.
        Returns DataFrame with columns: Open, High, Low, Close, Volume.
        Index should be DatetimeIndex.
        """
        pass

    @abstractmethod
    def get_latest_price(self, symbol: str) -> float:
        """
        Fetch the single latest price.
        """
        pass


class YahooFinanceProvider(MarketDataProvider):
    """
    Current MVP Implementation using Yahoo Finance.

    [FUTURE SWAP POINT]:
    To upgrade to MASSIVE API, implement a new class 'MassiveProvider(MarketDataProvider)'
    that respects the same interface methods below. Then, instantiate that class in the scripts.
    """

    def get_historical_data(
        self, symbol: str, start_date: str = None, period: str = "5y"
    ) -> pd.DataFrame:
        # yfinance logic
        ticker = yf.Ticker(symbol)
        # auto_adjust=False to match "adjust=False" in some EMA calculations if needed,
        # but standard valid logic uses Adj Close or Close.
        # The prompt uses 'Close'. Keep it simple.
        df = ticker.history(period=period, auto_adjust=False)
        return df

    def get_latest_price(self, symbol: str) -> float:
        ticker = yf.Ticker(symbol)
        # Get the fast info or 1d history
        # fast_info is better for latest price
        try:
            return ticker.fast_info["last_price"]
        except:
            # Fallback
            df = ticker.history(period="1d")
            if not df.empty:
                return df["Close"].iloc[-1]
            return 0.0
