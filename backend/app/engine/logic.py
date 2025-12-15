import pandas as pd
import numpy as np


class SignalLogic:
    """
    Deterministic Rule-Based Signal Engine (AI #1).

    This class is the single source of truth for all signal calculations.
    It strictly adheres to the following constraints:
    - NO ML or Probabilistic models.
    - Deterministic EMAC9 vs SMA18 crossovers.
    - Configurable layers (1%, 2%, 5%) for signal filtering.
    """

    @staticmethod
    def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Computes technical indicators required for the trading strategy.

        Indicators:
        - EMAC9: 9-day Exponential Moving Average (Close).
        - SMA18: 18-day Simple Moving Average (Close).
        - SMA30: 30-day Simple Moving Average (Close).

        Args:
            df (pd.DataFrame): DataFrame containing at least a 'Close' column.

        Returns:
            pd.DataFrame: The input DataFrame with 'EMAC9', 'SMA18', 'SMA30' columns added.
        """
        df = df.copy()
        df["EMAC9"] = df["Close"].ewm(span=9, adjust=False).mean()
        df["SMA18"] = df["Close"].rolling(window=18).mean()
        df["SMA30"] = df["Close"].rolling(window=30).mean()
        return df

    @staticmethod
    def detect_signals(df: pd.DataFrame) -> pd.DataFrame:
        """
        Detects crossover BUY and SELL events based on EMAC9 and SMA18.

        Logic:
        - BUY: EMAC9 crosses ABOVE SMA18 (Prev EMAC9 < Prev SMA18 AND Curr EMAC9 > Curr SMA18)
        - SELL: EMAC9 crosses BELOW SMA18 (Prev EMAC9 > Prev SMA18 AND Curr EMAC9 < Curr SMA18)

        Args:
            df (pd.DataFrame): DataFrame with indicators computed.

        Returns:
            pd.DataFrame: DataFrame with a 'raw_signal' column ('B', 'S', or None).
        """
        # We need previous row values, so we shift
        df["prev_EMAC9"] = df["EMAC9"].shift(1)
        df["prev_SMA18"] = df["SMA18"].shift(1)

        # Boolean masks for crossovers
        # Buy: Prev EMAC9 < Prev SMA18 AND Curr EMAC9 > Curr SMA18
        crossover_buy = (df["prev_EMAC9"] < df["prev_SMA18"]) & (
            df["EMAC9"] > df["SMA18"]
        )

        # Sell: Prev EMAC9 > Prev SMA18 AND Curr EMAC9 < Curr SMA18
        crossover_sell = (df["prev_EMAC9"] > df["prev_SMA18"]) & (
            df["EMAC9"] < df["SMA18"]
        )

        # Initialize signal column
        df["raw_signal"] = None
        df.loc[crossover_buy, "raw_signal"] = "B"
        df.loc[crossover_sell, "raw_signal"] = "S"

        return df

    @staticmethod
    def determine_layers(row) -> list[str]:
        """
        Applies configurable filters to a raw signal to determine which 'layers' accept it.

        Layers:
        - base: No filters.
        - filter_sma30: Rejects BUY if Price < SMA30.
        - filter_1pct: Rejects if |Price - EMAC9| < 1%.
        - filter_2pct: Rejects if |Price - EMAC9| < 2%.
        - filter_5pct: Rejects if |Price - EMAC9| < 5%.

        Args:
            row: A row from the DataFrame containing Price, Indicators, and Raw Signal.

        Returns:
            list[str]: A list of condition_layer strings that strictly validate this signal.
        """
        layers = ["base"]

        P = row["Close"]
        emac9 = row["EMAC9"]
        sma30 = row["SMA30"]
        signal = row["raw_signal"]

        if not signal:
            return []

        # --- Filter Logic ---
        # Note: If a filter implies "DO NOT TRIGGER", then if the condition is true,
        # we exclude it from that layer.

        # Filter SMA30: "IF P < SMA30 → DO NOT trigger Buy"
        # Implies: If Signal is Buy, valid only if P >= SMA30.
        # If Signal is Sell, logic doesn't explicitly forbid. Assuming valid.
        if signal == "B":
            if P >= sma30:
                layers.append("filter_sma30")
        else:
            # Sell signal is not affected by Condition 1 text
            layers.append("filter_sma30")

        # Percentage Filters: "IF |P - EMAC9| < X% → DO NOT trigger"
        diff_pct = abs(P - emac9) / P

        if diff_pct >= 0.01:
            layers.append("filter_1pct")

        if diff_pct >= 0.02:
            layers.append("filter_2pct")

        if diff_pct >= 0.05:
            layers.append("filter_5pct")

        return layers
