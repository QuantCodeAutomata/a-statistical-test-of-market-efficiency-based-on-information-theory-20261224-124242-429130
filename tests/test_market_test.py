import numpy as np
import pandas as pd
import pytest

from src.estimator import market_information
from src.market_test import efficiency_test, increase_indicators, rolling_information, summarize_test

LEVELS = (0.95, 0.99, 0.999)


def random_prices(size: int, seed: int = 0) -> pd.Series:
    steps = np.random.default_rng(seed).normal(0, 0.01, size)
    return pd.Series(100 * np.exp(np.cumsum(steps)), index=pd.bdate_range("2021-01-01", periods=size))


def test_flat_and_falling_prices_give_zero() -> None:
    prices = pd.Series([1.0, 2.0, 2.0, 1.0, 3.0], index=pd.bdate_range("2021-01-01", periods=5))
    assert increase_indicators(prices).tolist() == [1, 0, 0, 1]


def test_window_holds_the_last_returns() -> None:
    prices = random_prices(160)
    information = rolling_information(prices, 100, 1)
    assert information.index[0] == prices.index[100]
    assert len(information) == 60
    expected = market_information(increase_indicators(prices).to_numpy()[-100:], 1)[0]
    assert information.iloc[-1] == pytest.approx(expected)


def test_no_look_ahead() -> None:
    prices = random_prices(160)
    changed = prices.copy()
    changed.iloc[130:] = changed.iloc[130:].to_numpy()[::-1]
    before = rolling_information(prices, 100, 1)
    after = rolling_information(changed, 100, 1)
    pd.testing.assert_series_equal(before.iloc[:30], after.iloc[:30])


def test_predictable_series_is_rejected() -> None:
    prices = pd.Series([1.0, 2.0] * 60, index=pd.bdate_range("2021-01-01", periods=120))
    table = efficiency_test(prices, 100, 1, LEVELS)
    summary = summarize_test(table, LEVELS)
    assert summary["rejected_0.999_pct"] == 100.0
    assert summary["mean_information"] == pytest.approx(1.0)


def test_rejections_are_nested_across_levels() -> None:
    table = efficiency_test(random_prices(600, seed=4), 100, 1, LEVELS)
    assert (table["reject_0.99"] <= table["reject_0.95"]).all()
    assert (table["reject_0.999"] <= table["reject_0.99"]).all()


@pytest.mark.parametrize("prices", [[1.0, np.nan, 2.0], [1.0, -1.0, 2.0]])
def test_bad_prices_are_rejected(prices: list[float]) -> None:
    with pytest.raises(ValueError):
        increase_indicators(pd.Series(prices))


def test_short_history_is_rejected() -> None:
    with pytest.raises(ValueError):
        rolling_information(random_prices(100), 100, 1)
