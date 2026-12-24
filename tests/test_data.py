import numpy as np
import pandas as pd
import pytest

from data.data_loader import DataloaderError, parse_bars
from data.generate_synthetic import efficient_market_indicators

BAR = {"open": 1.0, "high": 2.0, "low": 0.5, "close": 1.5, "volume": 10}


def test_massive_and_yahoo_rows_map_to_the_same_day() -> None:
    massive = parse_bars([{"timestamp": "2021-01-04T05:00:00+00:00", **BAR}])
    yahoo = parse_bars([{"Date": "2021-01-04T00:00:00+00:00", **BAR}])
    assert massive.index[0] == yahoo.index[0] == pd.Timestamp("2021-01-04")


@pytest.mark.parametrize(
    "rows",
    [
        [],
        [{"timestamp": "2021-01-04T05:00:00+00:00", "close": 1.0}],
        [{"Date": "2021-01-04", **BAR}, {"Date": "2021-01-04", **BAR}],
        [{"Date": "2021-01-04", **BAR, "close": 0.0}],
    ],
)
def test_unexpected_answers_fail(rows: list[dict]) -> None:
    with pytest.raises(DataloaderError):
        parse_bars(rows)


def test_synthetic_indicators_are_fair_and_reproducible() -> None:
    first = efficient_market_indicators(100, 1000, np.random.default_rng(5))
    second = efficient_market_indicators(100, 1000, np.random.default_rng(5))
    assert first.shape == (100, 1000) and (first == second).all()
    assert set(np.unique(first)) == {0, 1}
    assert first.mean() == pytest.approx(0.5, abs=0.01)
    with pytest.raises(ValueError):
        efficient_market_indicators(0, 10, np.random.default_rng(5))
