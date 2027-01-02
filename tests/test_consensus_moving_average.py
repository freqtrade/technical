import pytest
from pandas import DataFrame

from technical.consensus.consensus import Consensus


def _trend(step: float) -> DataFrame:
    close = [200.0 + step * i + (step if i % 2 else -step) for i in range(120)]
    return DataFrame(
        {
            "open": close,
            "high": [c + 1.0 for c in close],
            "low": [c - 1.0 for c in close],
            "close": close,
            "volume": [1000.0] * len(close),
        }
    )


@pytest.mark.parametrize(
    "method,kwargs",
    [
        ("evaluate_sma", {"period": 20}),
        ("evaluate_hull", {}),
        ("evaluate_vwma", {"period": 20}),
        ("evaluate_ichimoku", {}),
    ],
)
@pytest.mark.parametrize("step,expected_buy,expected_sell", [(1.0, 100, 0), (-1.0, 0, 100)])
def test_moving_averages_vote_with_the_trend(method, kwargs, step, expected_buy, expected_sell):
    # The last candle closes above its averages in the uptrend, below them in the downtrend
    consensus = Consensus(_trend(step))
    getattr(consensus, method)(**kwargs)

    score = consensus.score()

    assert score["buy"].iloc[-1] == expected_buy
    assert score["sell"].iloc[-1] == expected_sell
