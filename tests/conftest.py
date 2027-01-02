# pragma pylint: disable=missing-docstring
import json
import logging
from pathlib import Path

import pytest
from pandas import DataFrame
from syrupy.extensions.single_file import SingleFileAmberSnapshotExtension

from technical.util import ticker_history_to_dataframe


logging.getLogger("").setLevel(logging.INFO)


@pytest.fixture(scope="class")
def testdata_1m_btc() -> DataFrame:
    with Path("tests/testdata/UNITTEST_BTC-1m.json").open() as data_file:
        return ticker_history_to_dataframe(json.load(data_file))


@pytest.fixture
def snapshot(snapshot):
    return snapshot.use_extension(SingleFileAmberSnapshotExtension)
