"""Exp. 2: Kolmogorov-Smirnov assessment of the gamma approximation against n (Fig. 4)."""

import numpy as np
import pandas as pd

from data.generate_synthetic import efficient_market_indicators
from src import config
from src.asymptotics import ks_critical_values, ks_line_p_values, ks_statistic
from src.estimator import market_information
from src.evaluation import save_table, verdict
from src.plotting import plot_ks


def simulated_ks(n: int, rng: np.random.Generator) -> tuple[float, float]:
    """KS statistics of one set of EXP2_N_PATHS simulated estimates of length n.

    The first uses p_i = n_i / (n - L). The second uses p_i = n_i / n, which multiplies
    every estimate by (n - L) / n.
    """
    indicators = efficient_market_indicators(config.EXP2_N_PATHS, n, rng)
    values = market_information(indicators, config.EXP2_LENGTH)
    rescaled = values * (n - config.EXP2_LENGTH) / n
    return (
        ks_statistic(values, config.EXP2_LENGTH, n),
        ks_statistic(rescaled, config.EXP2_LENGTH, n),
    )


def validity_threshold(n_grid: np.ndarray, statistics: np.ndarray, critical: float) -> float:
    """Smallest n of the grid from which the statistic stays below `critical` (NaN: never)."""
    above = np.flatnonzero(statistics >= critical)
    if above.size == 0:
        return float(n_grid[0])
    return float(n_grid[above[-1] + 1]) if above[-1] + 1 < len(n_grid) else np.nan


def main() -> None:
    """One seeded run over the n grid, plus replications for the Monte Carlo dispersion."""
    n_grid = np.array(config.EXP2_N_GRID)
    rng = np.random.default_rng(config.SEED)
    statistics = np.array([simulated_ks(n, rng)[0] for n in n_grid])

    replications = np.array([
        [simulated_ks(n, rng) for n in n_grid] for _ in range(config.EXP2_N_REPLICATIONS)
    ])
    low, median, high = np.quantile(replications[:, :, 0], (0.025, 0.5, 0.975), axis=0)

    critical = ks_critical_values(config.EXP2_N_PATHS, config.EXP2_ALPHAS)
    table = pd.DataFrame({
        "n": n_grid,
        "ks_statistic": statistics,
        "paper_ks": config.EXP2_PAPER_KS,
        "p_value": ks_line_p_values(tuple(statistics), config.EXP2_N_PATHS),
        "replication_q025": low,
        "replication_median": median,
        "replication_q975": high,
        "replication_median_p_over_n": np.median(replications[:, :, 1], axis=0),
    })
    table["verdict"] = [
        verdict(value, paper, config.EXP2_READ_RESOLUTION)
        for value, paper in zip(statistics, config.EXP2_PAPER_KS)
    ]
    table["paper_in_replication_range"] = (table["paper_ks"] >= low) & (table["paper_ks"] <= high)
    save_table(table, "exp2_ks")

    paper_lines = np.array(config.EXP2_PAPER_CRITICAL)
    lines = pd.DataFrame({
        "p_value": config.EXP2_ALPHAS,
        "critical_value": critical,
        "paper_line": paper_lines,
        "verdict": [verdict(v, p) for v, p in zip(critical, paper_lines)],
        "p_value_at_paper_line": ks_line_p_values(config.EXP2_PAPER_CRITICAL, config.EXP2_N_PATHS),
        "valid_from_n": [validity_threshold(n_grid, statistics, c) for c in critical],
        "median_valid_from_n": [validity_threshold(n_grid, median, c) for c in critical],
        "valid_from_n_paper_line": [validity_threshold(n_grid, statistics, c) for c in paper_lines],
        "paper_points_valid_from_n": [
            validity_threshold(n_grid, np.array(config.EXP2_PAPER_KS), c) for c in paper_lines
        ],
    })
    save_table(lines, "exp2_critical")

    plot_ks(
        n_grid, statistics, critical, config.EXP2_ALPHAS, config.EXP2_PAPER_KS, (low, high),
        config.RESULTS_DIR / "exp2_ks.png",
    )


if __name__ == "__main__":
    main()
