import numpy as np
import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from technical.indicators import trend_trader


def test_reference_and_no_lookahead(testdata_1m_btc):
    frame = testdata_1m_btc.iloc[:100].set_index("date")
    # Independently calculate each rolling window and carry the prior state.
    length, multiplier = 3, 1.0
    weight_sum = length * (length + 1) / 2
    previous_line, previous_direction = frame.close.iloc[0], 0
    lines, directions = [], []
    for i, close in enumerate(frame.close):
        if i >= length:
            ranges = [
                max(
                    frame.high.iloc[j] - frame.low.iloc[j],
                    abs(frame.high.iloc[j] - frame.close.iloc[j - 1]) if j else 0,
                    abs(frame.low.iloc[j] - frame.close.iloc[j - 1]) if j else 0,
                )
                for j in range(i - length, i)
            ]
            average = sum((j + 1) * value for j, value in enumerate(ranges)) / weight_sum
            window = frame.iloc[i - length : i]
            upper = window.high.max() - multiplier * average
            lower = window.low.min() + multiplier * average
            if close > max(upper, lower):
                previous_line = upper
            elif close < min(upper, lower):
                previous_line = lower
        previous_direction = (
            1 if close > previous_line else -1 if close < previous_line else previous_direction
        )
        lines.append(previous_line)
        directions.append(previous_direction)
    original = frame.copy(deep=True)
    result = trend_trader(frame, length=length, multiplier=multiplier)
    np.testing.assert_allclose(result.trend, lines)
    np.testing.assert_array_equal(result.direction, directions)
    assert set(directions) == {-1, 0, 1}
    assert_frame_equal(frame, original)
    assert_frame_equal(trend_trader(frame.iloc[:50], length, multiplier), result.iloc[:50])


def test_defaults_empty_and_short_history(testdata_1m_btc):
    frame = testdata_1m_btc.iloc[1:6]
    result = trend_trader(frame)
    np.testing.assert_array_equal(result.trend, frame.close.iloc[0])
    np.testing.assert_array_equal(result.direction, [0, 0, 1, 1, -1])
    assert result.index.equals(frame.index)
    assert_frame_equal(trend_trader(frame.iloc[:0]), result.iloc[:0])


@pytest.mark.parametrize("length,multiplier", [(0, 3), (2, 0), (2, -1)])
def test_invalid_parameters(testdata_1m_btc, length, multiplier):
    with pytest.raises(ValueError):
        trend_trader(testdata_1m_btc, length, multiplier)


def test_one_period_and_nondefault_index():
    frame = pd.DataFrame(
        {"high": [11, 21, 6], "low": [9, 19, 4], "close": [10, 20, 5]}, index=[12, 25, 97]
    )
    result = trend_trader(frame, length=1, multiplier=1)
    # Previous high minus range: 11 - 2. Previous low plus range: 19 + 11.
    np.testing.assert_allclose(result.trend, [10, 9, 30])
    np.testing.assert_array_equal(result.direction, [0, 1, -1])
    assert result.index.equals(frame.index)


def test_weighted_range_recovers_after_missing_bar():
    frame = pd.DataFrame(
        {
            "high": [11, 11, np.nan, 12, 11, 21],
            "low": [9, 9, np.nan, 8, 9, 19],
            "close": [10, 10, np.nan, 10, 10, 20],
        }
    )
    result = trend_trader(frame, length=2, multiplier=1)
    # On the last bar both limits are available again, with WMA = (4 + 2 * 2) / 3.
    np.testing.assert_allclose(result.trend, [10, 10, 10, 10, 10, 12 - 8 / 3])
    np.testing.assert_array_equal(result.direction, [0, 0, 0, 0, 0, 1])


def test_first_valid_close_after_missing_data():
    frame = pd.DataFrame(
        {"high": [np.nan, 11, 11], "low": [np.nan, 9, 9], "close": [np.nan, 10, 9]}
    )
    result = trend_trader(frame)
    np.testing.assert_allclose(result.trend, [np.nan, 10, 10])
    np.testing.assert_array_equal(result.direction, [0, 0, -1])
