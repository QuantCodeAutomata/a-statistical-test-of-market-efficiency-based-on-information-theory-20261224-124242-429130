"""Asymptotic bound of the remainder R(t, n_j) of Theorem 2 (Sec. 3.2.1, Eq. 10).

Custom implementation: no library provides this bound.
"""

from math import comb, factorial

import numpy as np


def lah_number(k: int, l: int) -> int:
    """Lah number L(k, l) = C(k-1, l-1) k!/l!, as defined in Theorem 2."""
    if not 1 <= l <= k:
        raise ValueError(f"need 1 <= l <= k, got k={k}, l={l}")
    return comb(k - 1, l - 1) * factorial(k) // factorial(l)


def remainder_bound(n_j: np.ndarray, q: float, t: float, p: float) -> np.ndarray:
    """Upper bound of |R(t, n_j)| for large n_j (Eq. 10 with epsilon = 1).

    Parameters
    ----------
    n_j : number of observations of prefix j (scalar or array, > 0)
    q : free parameter of the Hoelder inequality, q > 1
    t : argument of the characteristic function
    p : probability p_j^L of the prefix
    """
    n_values = np.asarray(n_j, dtype=float)
    if q <= 1 or not 0 < p <= 1 or (n_values <= 0).any():
        raise ValueError("need q > 1, 0 < p <= 1 and n_j > 0")
    base = abs(2**5 * t * p / (15 * np.log(2)))
    series = sum(base**l * lah_number(4, l) / (5 * q * l - 1) ** (1 / q) for l in range(1, 5))
    constant = (q - 1) ** (1 - 1 / q) * (4 * q - 1) ** 3 * series / 96
    return constant * n_values ** (-2 + 1 / (2 * q))
