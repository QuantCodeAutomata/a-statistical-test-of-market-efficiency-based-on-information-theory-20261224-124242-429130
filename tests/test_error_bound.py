import numpy as np
import pytest

from src import config
from src.error_bound import lah_number, remainder_bound


def test_lah_numbers_of_order_four() -> None:
    assert [lah_number(4, l) for l in range(1, 5)] == [24, 36, 12, 1]
    with pytest.raises(ValueError):
        lah_number(4, 5)


def test_bound_increases_with_q() -> None:
    n = np.array(config.EXP3_N_VALUES, dtype=float)
    bounds = np.array([remainder_bound(n, q, 1.0, 0.5) for q in config.EXP3_Q_VALUES])
    assert (np.diff(bounds, axis=0) > 0).all()
    assert (np.diff(bounds, axis=1) < 0).all()


@pytest.mark.parametrize("q", [2, 3, 4, 5])
def test_decay_exponent(q: int) -> None:
    ratio = remainder_bound(2000.0, q, 1.0, 0.5) / remainder_bound(200.0, q, 1.0, 0.5)
    assert np.log10(ratio) == pytest.approx(-2 + 1 / (2 * q))


def test_values_at_200_observations() -> None:
    computed = [float(remainder_bound(200, q, 1.0, 0.5)) for q in (2, 3, 4, 5)]
    assert computed == pytest.approx([0.013735, 0.075710, 0.269884, 0.730594], rel=1e-4)


def test_bound_vanishes_at_t_zero() -> None:
    assert remainder_bound(100.0, 2, 0.0, 0.5) == 0.0


@pytest.mark.parametrize("n_j,q,p", [(100, 1, 0.5), (0, 2, 0.5), (100, 2, 0.0), (100, 2, 1.5)])
def test_invalid_arguments_are_rejected(n_j: float, q: float, p: float) -> None:
    with pytest.raises(ValueError):
        remainder_bound(n_j, q, 1.0, p)
