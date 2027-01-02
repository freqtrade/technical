"""helper file for calculating touches and bounces of or under supports and resistances"""

import numpy as np
from pandas import DataFrame, Series


def bounce(dataframe: DataFrame, level) -> Series:
    """

    :param dataframe:
    :param level:
    :return:
      1 if it bounces up
      0 if no bounce
     -1 if it bounces below
    """

    open_ = dataframe["open"]
    close = dataframe["close"]
    touched_up = touches(dataframe, level).shift(1) == 1
    above = (open_ > level) & (close > level)
    below = (open_ < level) & (close < level)

    return Series(
        np.select([touched_up & above, touched_up & below], [1, -1], default=0),
        index=dataframe.index,
    )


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

    open_ = dataframe["open"]
    close = dataframe["close"]
    high = dataframe["high"]
    low = dataframe["low"]

    touched = (high > level) & (low < level)
    direction = np.where(open_ >= close, -1, 1)

    return Series(np.where(touched, direction, 0), index=dataframe.index)
