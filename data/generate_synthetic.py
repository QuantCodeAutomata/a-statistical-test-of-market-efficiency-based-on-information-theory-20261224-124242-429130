"""Synthetic data of the Monte Carlo experiments (Sec. 3.2.2): efficient-market indicators."""

import numpy as np


def efficient_market_indicators(n_paths: int, n: int, rng: np.random.Generator) -> np.ndarray:
    """Independent trajectories of iid Bernoulli(1/2) increase indicators X_1, ..., X_n.

    Parameters
    ----------
    n_paths : number of trajectories
    n : number of indicators per trajectory
    rng : numpy random generator

    Returns
    -------
    Array of 0/1 (int8), shape (n_paths, n).
    """
    if n_paths < 1 or n < 1:
        raise ValueError(f"need n_paths >= 1 and n >= 1, got {n_paths}, {n}")
    return rng.integers(0, 2, size=(n_paths, n), dtype=np.int8)
