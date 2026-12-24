import numpy as np
import pytest

from data.generate_synthetic import efficient_market_indicators
from src.asymptotics import (
    confidence_thresholds,
    information_distribution,
    ks_critical_values,
    ks_line_p_values,
    ks_statistic,
    p_value,
)
from src.estimator import market_information


@pytest.mark.parametrize("length,n", [(1, 100), (2, 4000), (3, 50)])
def test_gamma_parameters(length: int, n: int) -> None:
    law = information_distribution(length, n)
    shape, scale = 2 ** (length - 1), 1 / (n * np.log(2))
    assert law.mean() == pytest.approx(shape * scale)
    assert law.var() == pytest.approx(shape * scale**2)


def test_thresholds_of_the_100_return_test() -> None:
    thresholds = confidence_thresholds((0.95, 0.99, 0.999), 1, 100)
    assert thresholds == pytest.approx([0.0432, 0.0664, 0.0997], abs=5e-5)
    assert p_value(thresholds, 1, 100) == pytest.approx([0.05, 0.01, 0.001])


def test_p_value_decreases_with_information() -> None:
    values = p_value(np.array([0.0, 0.01, 0.05, 1.0]), 1, 100)
    assert values[0] == 1.0 and (np.diff(values) < 0).all()


@pytest.mark.parametrize("length,n", [(1, 1000), (2, 4000)])
def test_simulated_estimator_follows_the_gamma_law(length: int, n: int) -> None:
    x = efficient_market_indicators(2000, n, np.random.default_rng(3))
    values = market_information(x, length)
    assert values.mean() == pytest.approx(information_distribution(length, n).mean(), rel=0.1)
    assert ks_statistic(values, length, n) < 0.05


def test_ks_statistic_of_one_point() -> None:
    law = information_distribution(1, 100)
    assert ks_statistic(np.array([law.median()]), 1, 100) == pytest.approx(0.5)


def test_ks_critical_values_invert_p_values() -> None:
    critical = ks_critical_values(1000, (0.05, 0.01, 0.001))
    assert (np.diff(critical) > 0).all()
    assert ks_line_p_values(tuple(critical), 1000) == pytest.approx([0.05, 0.01, 0.001])


def test_invalid_arguments_are_rejected() -> None:
    with pytest.raises(ValueError):
        information_distribution(1, 0)
    with pytest.raises(ValueError):
        ks_statistic(np.array([]), 1, 100)
