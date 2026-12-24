"""Exp. 3: asymptotic error bound of Theorem 2 as a function of q and n_j (Fig. 1)."""

import numpy as np
import pandas as pd

from src import config
from src.error_bound import remainder_bound
from src.evaluation import save_table, verdict
from src.plotting import plot_bounds


def bounds_at(n_values: np.ndarray) -> dict[int, np.ndarray]:
    """Bound of Eq. 10 for every q of Fig. 1 at the given n_j."""
    return {
        q: remainder_bound(n_values, q, config.EXP3_T, config.EXP3_P)
        for q in config.EXP3_Q_VALUES
    }


def comparison_table(n_values: np.ndarray) -> pd.DataFrame:
    """One row per (q, n_j): computed bound, reading of Fig. 1 and verdict."""
    rows = []
    computed = bounds_at(n_values)
    for q, readings in zip(config.EXP3_Q_VALUES, config.EXP3_PAPER_BOUNDS, strict=True):
        for n_j, value, paper in zip(n_values, computed[q], readings, strict=True):
            hidden = paper is None
            rows.append({
                "q": q,
                "n_j": int(n_j),
                "bound": value,
                "paper_reading": paper,
                # A curve hidden by the axis only says that the value is below half a line width.
                "verdict": (
                    ("reproduced" if value <= 2 * config.EXP3_READ_RESOLUTION else "not reproduced")
                    if hidden else verdict(value, paper, config.EXP3_READ_RESOLUTION)
                ),
            })
    return pd.DataFrame(rows)


def rate_table(n_values: np.ndarray) -> pd.DataFrame:
    """Fitted decay exponent per q, its theoretical value and the n_j where q = 2 stops being lowest."""
    computed = bounds_at(n_values)
    rows = []
    for q, values in computed.items():
        slope = np.polyfit(np.log(n_values), np.log(values), 1)[0]
        theory = -2 + 1 / (2 * q)
        base_q = config.EXP3_Q_VALUES[0]
        base_theory = -2 + 1 / (2 * base_q)
        crossover = np.nan
        if q != base_q:
            # C_base * n^a = C_q * n^b at n = (C_q / C_base)^(1 / (a - b)).
            ratio = (values[0] / n_values[0] ** theory) / (computed[base_q][0] / n_values[0] ** base_theory)
            crossover = ratio ** (1 / (base_theory - theory))
        rows.append({
            "q": q,
            "fitted_exponent": slope,
            "theoretical_exponent": theory,
            "crosses_q2_bound_at_n_j": crossover,
        })
    return pd.DataFrame(rows)


def main() -> None:
    """Tabulate the bound at the ticks of Fig. 1 and plot it over the plotted range."""
    n_values = np.array(config.EXP3_N_VALUES, dtype=float)
    table = comparison_table(n_values)
    save_table(table, "exp3_bounds")
    save_table(rate_table(n_values), "exp3_rates")

    plot_grid = np.arange(config.EXP3_PLOT_RANGE[0], config.EXP3_PLOT_RANGE[1] + 1, dtype=float)
    paper = dict(zip(config.EXP3_Q_VALUES, config.EXP3_PAPER_BOUNDS, strict=True))
    plot_bounds(
        plot_grid, bounds_at(plot_grid), n_values, paper, config.RESULTS_DIR / "exp3_bounds.png"
    )


if __name__ == "__main__":
    main()
