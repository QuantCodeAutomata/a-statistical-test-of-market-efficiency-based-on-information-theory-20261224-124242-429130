"""Asymptotic distribution of the estimator under the EMH and KS comparison (Sec. 3.2.2)."""

import numpy as np
from scipy import stats


def information_distribution(length: int, n: int) -> stats.rv_continuous:
    """Gamma(k = 2^(L-1), theta = 1/(ln(2) n)) law of I^{L+1} under market efficiency (scipy.stats.gamma)."""
    if length < 1 or n < 1:
        raise ValueError(f"need L >= 1 and n >= 1, got L={length}, n={n}")
    return stats.gamma(a=2 ** (length - 1), scale=1.0 / (np.log(2) * n))


def p_value(information: np.ndarray, length: int, n: int) -> np.ndarray:
    """p = 1 - F_Gamma(I) of the efficiency test (Sec. 3.3)."""
    return information_distribution(length, n).sf(np.asarray(information, dtype=float))


def confidence_thresholds(levels: tuple[float, ...], length: int, n: int) -> np.ndarray:
    """Information values above which the EMH is rejected at each confidence level (Sec. 3.3)."""
    return information_distribution(length, n).ppf(np.asarray(levels, dtype=float))


def ks_statistic(values: np.ndarray, length: int, n: int) -> float:
    """Two-sided Kolmogorov-Smirnov distance between `values` and the gamma law (scipy.stats.kstest)."""
    sample = np.asarray(values, dtype=float)
    if sample.size == 0:
        raise ValueError("empty sample")
    return float(stats.kstest(sample, information_distribution(length, n).cdf).statistic)


def ks_critical_values(n_samples: int, alphas: tuple[float, ...]) -> np.ndarray:
    """Two-sided critical KS statistics for `n_samples` observations (scipy.stats.kstwo)."""
    return stats.kstwo.isf(np.asarray(alphas, dtype=float), n_samples)


def ks_line_p_values(statistics: tuple[float, ...], n_samples: int) -> np.ndarray:
    """p-values that the two-sided KS test attaches to given statistic levels."""
    return stats.kstwo.sf(np.asarray(statistics, dtype=float), n_samples)
