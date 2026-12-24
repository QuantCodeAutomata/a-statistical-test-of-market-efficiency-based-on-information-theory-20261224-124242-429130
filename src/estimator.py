"""Estimator of market information (Sec. 2 and Sec. 3.1 of the paper)."""

import numpy as np
from scipy.special import xlogy


def prefix_counts(indicators: np.ndarray, length: int) -> tuple[np.ndarray, np.ndarray]:
    """Occurrences of every prefix and of its continuation by an increase.

    Windows are overlapping: the prefix (X_t, ..., X_{t+L-1}) with suffix X_{t+L},
    t = 1, ..., n-L.

    Parameters
    ----------
    indicators : array of 0/1, shape (n_paths, n)
    length : prefix length L >= 1

    Returns
    -------
    (n_i, n_i_up), both of shape (n_paths, 2**L), indexed by the binary value of the prefix.
    """
    x = np.asarray(indicators)
    if x.ndim != 2:
        raise ValueError("indicators must have shape (n_paths, n)")
    if length < 1 or x.shape[1] <= length:
        raise ValueError(f"need 1 <= L < n, got L={length}, n={x.shape[1]}")
    if not np.isin(x, (0, 1)).all():
        raise ValueError("indicators must be 0 or 1")
    x = x.astype(np.int64)
    n_paths, n_windows, n_prefixes = x.shape[0], x.shape[1] - length, 2**length
    codes = np.zeros((n_paths, n_windows), dtype=np.int64)
    for lag in range(length):
        codes = 2 * codes + x[:, lag : lag + n_windows]
    cells = (codes + n_prefixes * np.arange(n_paths)[:, None]).ravel()
    size = n_paths * n_prefixes
    total = np.bincount(cells, minlength=size)
    up = np.bincount(cells, weights=x[:, length:].ravel(), minlength=size)
    return total.reshape(n_paths, n_prefixes), up.reshape(n_paths, n_prefixes)


def empirical_probabilities(indicators: np.ndarray, length: int) -> tuple[np.ndarray, np.ndarray]:
    """Prefix probabilities p_i and conditional probabilities of an increase pi_i.

    p_i = n_i / (n - L), so that the p_i sum to one; pi_i is set to 0 for prefixes that
    never occur, whose weight p_i = 0 removes them (0 * log2(0) = 0).
    """
    total, up = prefix_counts(indicators, length)
    p = total / total.sum(axis=1, keepdims=True)
    pi = np.divide(up, total, out=np.zeros_like(up), where=total > 0)
    return p, pi


def entropy_star(p: np.ndarray) -> np.ndarray:
    """H*^{L+1} = -sum_i p_i log2(p_i / 2) = 1 + H^L (Eq. 2): entropy of an efficient market."""
    return -(xlogy(p, p / 2.0)).sum(axis=-1) / np.log(2)


def entropy_next(p: np.ndarray, pi: np.ndarray) -> np.ndarray:
    """H^{L+1}, entropy of the sequences of length L+1 (Eq. 1)."""
    up, down = p * pi, p * (1.0 - pi)
    return -(xlogy(up, up) + xlogy(down, down)).sum(axis=-1) / np.log(2)


def market_information(indicators: np.ndarray, length: int) -> np.ndarray:
    """Estimated market information I^{L+1} = H*^{L+1} - H^{L+1} in bits (Eq. 3, Sec. 3.1).

    Parameters
    ----------
    indicators : array of 0/1, shape (n,) or (n_paths, n)
    length : prefix length L >= 1

    Returns
    -------
    Array of shape (n_paths,), one non-negative value per trajectory.
    """
    x = np.atleast_2d(np.asarray(indicators))
    p, pi = empirical_probabilities(x, length)
    information = entropy_star(p) - entropy_next(p, pi)
    assert (information > -1e-9).all(), "market information must be non-negative"
    # Remove the floating-point residue of exact zeros.
    return np.where(information < 1e-12, 0.0, information)
