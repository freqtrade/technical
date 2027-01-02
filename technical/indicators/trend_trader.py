from math import isnan

import numpy as np
import talib as ta
from pandas import DataFrame


def trend_trader(dataframe: DataFrame, length: int = 21, multiplier: float = 3.0) -> DataFrame:
    """Calculate Andrew Abraham's Trend Trader trailing level and direction.

    The limits use the previous bar's rolling high and low and weighted true
    range. The level starts at the first valid close and changes only when the close
    crosses both limits. Direction is 1 above the level, -1 below it, and retains
    its previous value on equality.

    Reference: https://www.tradingview.com/script/j1etwXMQ-Trend-Trader-Strategy/

    :param dataframe: Candles with high, low and close columns in chronological order.
    :param length: Lookback for the extremes and the weighted mean of true ranges.
    :param multiplier: Positive factor applied to the weighted mean.
    :return: Trend level (``trend``) and integer ``direction`` on the input index.
    """
    if length < 1:
        raise ValueError("length must be greater than zero")
    if not np.isfinite(multiplier) or multiplier <= 0:
        raise ValueError("multiplier must be finite and greater than zero")

    high = dataframe["high"].astype(float)
    low = dataframe["low"].astype(float)
    close = dataframe["close"].astype(float)
    levels = np.empty(len(close))
    directions = np.zeros(len(close), dtype=int)

    # ATR(1) uses the bar's own range when there is no previous close.
    previous = close.shift()
    true_range = np.maximum(high, previous.fillna(high)) - np.minimum(low, previous.fillna(low))
    average = true_range.copy()
    if length > 1:
        # TA-Lib's WMA cannot recover from an internal NaN. Keep the gaps in place.
        valid = true_range.notna()
        average.loc[valid] = ta.WMA(true_range[valid].to_numpy(), timeperiod=length)

    upper = (high.rolling(length).max() - average * multiplier).shift()
    lower = (low.rolling(length).min() + average * multiplier).shift()
    level, direction = np.nan, 0
    for i, (price, hi, lo) in enumerate(zip(close, upper, lower, strict=True)):
        if price > hi and price > lo:
            level = hi
        elif price < lo and price < hi:
            level = lo
        elif isnan(level):
            level = price
        direction = 1 if price > level else -1 if price < level else direction
        levels[i], directions[i] = level, direction
    return DataFrame({"trend": levels, "direction": directions}, index=dataframe.index)
