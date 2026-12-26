# pragma pylint: disable=missing-docstring

import pandas as pd

from technical.indicator_helpers import ehlers_super_smoother, went_down, went_up


def test_ehlers_super_smoother():
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0], index=[10, 20, 30, 40, 50], name="close")
    expected = pd.Series(
        [1.0, 2.0, 2.4891187297267057, 3.1294482738031446, 3.992417330501415],
        index=series.index,
        name="close",
    )

    pd.testing.assert_series_equal(ehlers_super_smoother(series), expected)


def test_ehlers_super_smoother_short_series():
    for values in ([], [1.5], [1.5, 2.5]):
        series = pd.Series(values, dtype=float)
        pd.testing.assert_series_equal(ehlers_super_smoother(series), series)


def test_went_up():
    series = pd.Series([1, 2, 3, 1])
    assert went_up(series).equals(pd.Series([False, True, True, False]))


def test_went_down():
    series = pd.Series([1, 2, 3, 1])
    assert went_down(series).equals(pd.Series([False, False, False, True]))
