# resample.py


"""
==========================================================
Resample Module

Convert 3 Minute candles into

15 Minute
4 Hour
Daily

==========================================================
"""

import pandas as pd


# --------------------------------------------------------
# Prepare DataFrame
# --------------------------------------------------------

def prepare_dataframe(df):
    """
    Prepare dataframe for resampling.
    """

    if df.empty:
        return df

    df = df.copy()

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    df = df.sort_values("timestamp")

    df = df.set_index("timestamp")

    return df


# --------------------------------------------------------
# Generic Resample
# --------------------------------------------------------

def resample_ohlc(df, timeframe):
    """
    Generic OHLCV resampling.
    """

    df = prepare_dataframe(df)

    if df.empty:
        return df

    result = (
        df.resample(
            timeframe,
            label="right",
            closed="right"
        )
        .agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
                "volume": "sum"
            }
        )
        .dropna()
    )

    result = result.reset_index()

    return result


# --------------------------------------------------------
# 15 Minute
# --------------------------------------------------------

def get_15m(df):

    return resample_ohlc(df, "15min")


# --------------------------------------------------------
# 4 Hour
# --------------------------------------------------------

def get_4h(df):

    return resample_ohlc(df, "4h")


# --------------------------------------------------------
# Daily
# --------------------------------------------------------

def get_daily(df):

    return resample_ohlc(df, "1D")


# --------------------------------------------------------
# History Until Current Candle
# --------------------------------------------------------

def history_until(df, current_time):
    """
    Return only candles available
    up to current timestamp.

    Prevents future leakage.
    """

    current_time = pd.to_datetime(current_time)

    return df[df["timestamp"] <= current_time].copy()


# --------------------------------------------------------
# Multi Timeframe Builder
# --------------------------------------------------------

def build_timeframes(df_3m, current_time):
    """
    Build all higher timeframes
    using only historical data.

    Returns

    daily
    4h
    15m
    """

    history = history_until(df_3m, current_time)

    daily = get_daily(history)

    h4 = get_4h(history)

    m15 = get_15m(history)

    return daily, h4, m15