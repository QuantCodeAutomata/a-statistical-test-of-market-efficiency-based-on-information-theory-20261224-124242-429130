from collections import Counter

import numpy as np
import pytest

from data.generate_synthetic import efficient_market_indicators
from src.estimator import empirical_probabilities, market_information, prefix_counts


def brute_force_information(x: list[int], length: int) -> float:
    """Sum of f(p_i, pi_i) over the observed prefixes, counted one window at a time."""
    windows = len(x) - length
    total = Counter(tuple(x[t : t + length]) for t in range(windows))
    up = Counter(tuple(x[t : t + length]) for t in range(windows) if x[t + length] == 1)
    information = 0.0
    for prefix, count in total.items():
        p, pi = count / windows, up[prefix] / count
        joint = [p * pi, p * (1 - pi)]
        information += sum(v * np.log2(v) for v in joint if v > 0) - p * np.log2(p / 2)
    return information


@pytest.mark.parametrize("length,n", [(1, 2), (1, 100), (2, 50), (3, 400)])
def test_matches_window_by_window_count(length: int, n: int) -> None:
    x = efficient_market_indicators(5, n, np.random.default_rng(length * n))
    expected = [brute_force_information(row.tolist(), length) for row in x]
    assert market_information(x, length) == pytest.approx(expected, abs=1e-12)


def test_counts_of_a_known_sequence() -> None:
    total, up = prefix_counts(np.array([[0, 1, 1, 0, 1]]), 1)
    assert total.tolist() == [[2, 2]]
    assert up.tolist() == [[2, 1]]


@pytest.mark.parametrize("sequence", [[0, 1] * 20, [1] * 40, [0] * 40])
def test_deterministic_sequences_carry_one_bit(sequence: list[int]) -> None:
    assert market_information(np.array(sequence), 1)[0] == pytest.approx(1.0)


def test_unobserved_prefixes_have_zero_weight() -> None:
    p, pi = empirical_probabilities(np.ones((1, 10), dtype=int), 2)
    assert p.tolist() == [[0, 0, 0, 1]]
    assert pi[0, :3].tolist() == [0, 0, 0]


def test_information_lies_between_zero_and_one_bit() -> None:
    values = market_information(efficient_market_indicators(500, 30, np.random.default_rng(1)), 2)
    assert (values >= 0).all() and (values <= 1).all()


@pytest.mark.parametrize(
    "indicators,length", [([1], 1), ([], 1), ([0, 1, 0], 0), ([0, 1, 0], 3), ([0, 2, 1], 1)]
)
def test_invalid_input_is_rejected(indicators: list[int], length: int) -> None:
    with pytest.raises(ValueError):
        market_information(np.array(indicators), length)
