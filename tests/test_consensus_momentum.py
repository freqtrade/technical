import pytest
from pandas import DataFrame

from technical.consensus.consensus import Consensus


@pytest.mark.parametrize(
    "step,expected_buy,expected_sell",
    [(0.5, 100, 0), (-0.5, 0, 100), (0.0, 0, 0)],
)
def test_evaluate_momentum_votes_with_price_direction(step, expected_buy, expected_sell):
    # ta.MOM is a price difference, so it is centered on 0
    close = [50.0 + step * i for i in range(30)]
    consensus = Consensus(DataFrame({"close": close}))
    consensus.evaluate_momentum(period=10)

    score = consensus.score()

    assert score["buy"].iloc[-1] == expected_buy
    assert score["sell"].iloc[-1] == expected_sell
