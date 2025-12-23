import pandas_ta as ta

def add_indicators(df):
    """
    Adds required indicators to the DataFrame.
    """
    # Trend
    df.ta.sma(length=20, append=True)
    df.ta.sma(length=50, append=True)
    df.ta.sma(length=200, append=True)

    # Momentum
    df.ta.rsi(length=14, append=True)
    df.ta.macd(fast=12, slow=26, signal=9, append=True)

    # Volatility
    df.ta.atr(length=14, append=True)

    # Patterns (pandas_ta can identify some, but custom logic is often needed for specific setups)
    # We will implement custom pattern detection in strategies.py
    return df
