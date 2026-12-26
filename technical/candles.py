import numpy as np
import pandas as pd
import talib


def heikinashi(bars):
    """
    Heikin Ashi calculation: https://school.stockcharts.com/doku.php?id=chart_analysis:heikin_ashi

    Uses ta-lib's HA for the candles, and adds a few helper columns.
    """

    ha_open, ha_high, ha_low, ha_close = talib.HA(
        bars["open"], bars["high"], bars["low"], bars["close"]
    )

    result = pd.DataFrame(
        index=bars.index,
        data={
            "open": ha_open,
            "high": ha_high,
            "low": ha_low,
            "close": ha_close,
        },
    )

    # useful little helpers
    is_green = ha_close > ha_open
    upper_wick = np.where(is_green, ha_high - ha_close, ha_high - ha_open)
    lower_wick = np.where(is_green, ha_open - ha_low, ha_close - ha_low)

    # 1 if flat and green, -1 if flat and red, 0 if not flat
    result["flat_bottom"] = np.select([ha_open == ha_low, ha_close == ha_low], [1, -1], default=0)
    result["flat_top"] = np.select([ha_high == ha_close, ha_high == ha_open], [1, -1], default=0)
    # 1 if the wicks are longer than the body
    result["small_body"] = np.where(upper_wick + lower_wick > abs(ha_close - ha_open), 1, 0)
    # 1 on green, -1 on red
    result["candle"] = np.where(is_green, 1, -1)
    # 1 if red to green, -1 if green to red, 0 if there's no reversal
    prior_candle = result["candle"].shift(1)
    result["reversal"] = np.select(
        [
            (result["candle"] == 1) & (prior_candle == -1),
            (result["candle"] == -1) & (prior_candle == 1),
        ],
        [1, -1],
        default=0,
    )

    result["lower_wick"] = lower_wick
    result["upper_wick"] = upper_wick
    return result


def doji(dataframe, exact=False):
    """
    computes the dojis (near by default) or absolute
    :param dataframe:
    :param exact:
    :return:
    """
    if exact:
        result = dataframe["open"] == dataframe["close"]
    else:
        result = (dataframe["open"] - dataframe["close"]).abs() <= (
            (dataframe["high"] - dataframe["close"]) * 0.1
        )

    return result.apply(lambda x: 1 if x else 0)
