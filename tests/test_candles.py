import pandas as pd
import pytest

from technical.candles import heikinashi


@pytest.mark.parametrize("index", [range(10, 20), pd.date_range("2024-01-01", periods=10)])
def test_heikinashi_does_not_depend_on_index_labels(testdata_1m_btc, index):
    dataframe = testdata_1m_btc.iloc[:10].reset_index(drop=True)
    expected = heikinashi(dataframe)

    result = heikinashi(dataframe.set_axis(index))

    pd.testing.assert_frame_equal(result, expected.set_axis(index))
