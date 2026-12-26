"""
helper file for calculating touches and bounces of or under supports and resistances
"""

import numpy as np
from pandas import DataFrame, Series


def _touch(high, low, level, open, close):
    """
    was the given level touched
    :param high:
    :param low:
    :param level:
    :return:
    """
    if high > level and low < level:
        if open >= close:
            return -1
        else:
            return 1
    else:
        return 0


def _bounce(open, close, level, previous_touch):
    """
    did we bounce above the given level
    :param open:
    :param close:
    :param level:
    :param previous_touch
    :return:
    """

    if previous_touch == 1 and open > level and close > level:
        return 1
    elif previous_touch == 1 and open < level and close < level:
        return -1
    else:
        return 0


def bounce(dataframe: DataFrame, level) -> Series:
    """

    :param dataframe:
    :param level:
    :return:
      1 if it bounces up
      0 if no bounce
     -1 if it bounces below
    """

    open = dataframe["open"]
    close = dataframe["close"]
    touch = touches(dataframe, level).shift(1)

    return Series(np.vectorize(_bounce)(open, close, level, touch), index=dataframe.index)


def touches(dataframe: DataFrame, level) -> Series:
    """
    :param dataframe: our incoming dataframe
    :param level: where do we want to calculate the touches
    returns all the touches of the dataframe on the given level

    :returns
     1 if it touches and closes above
     0 if it doesn't touch
    -1 if it touches and closes below
    """

    open = dataframe["open"]
    close = dataframe["close"]
    high = dataframe["high"]
    low = dataframe["low"]

    return Series(np.vectorize(_touch)(high, low, level, open, close), index=dataframe.index)
