# pragma pylint: disable=missing-docstring

import pandas as pd
import talib as ta

from technical.indicator_helpers import (
    ehlers_super_smoother,
    fishers_inverse,
    went_down,
    went_up,
)


def test_went_up():
    series = pd.Series([1, 2, 3, 1])
    assert went_up(series).equals(pd.Series([False, True, True, False]))


def test_went_down():
    series = pd.Series([1, 2, 3, 1])
    assert went_down(series).equals(pd.Series([False, False, False, True]))


def test_ehlers_super_smoother(testdata_1m_btc, snapshot):
    input_df = testdata_1m_btc.iloc[-1000:].reset_index(drop=True)
    input_df["ehlers_super_smoother"] = ehlers_super_smoother(input_df["close"])
    input_df["ehlers_super_smoother_10"] = ehlers_super_smoother(input_df["close"], smoothing=10)
    assert snapshot == input_df.to_csv(index=False, float_format="%.10f")


def test_fishers_inverse(testdata_1m_btc, snapshot):
    input_df = testdata_1m_btc.iloc[-1000:].reset_index(drop=True)
    input_df["rsi"] = ta.RSI(input_df["close"].values, timeperiod=14)
    input_df["fishers_inverse"] = fishers_inverse(input_df["rsi"])
    input_df["fishers_inverse_5"] = fishers_inverse(input_df["rsi"], smoothing=5)
    assert snapshot == input_df.to_csv(index=False, float_format="%.10f")
