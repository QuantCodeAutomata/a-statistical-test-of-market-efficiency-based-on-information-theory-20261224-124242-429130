"""Exp. 1: Monte Carlo validation of the asymptotic gamma law of the estimator (Figs. 2-3)."""

import numpy as np
import pandas as pd

from data.generate_synthetic import efficient_market_indicators
from src import config
from src.estimator import market_information
from src.evaluation import distribution_summary, level_comparison, save_table, verdict
from src.plotting import plot_distribution

# Reading precision of Figs. 2-3, in the units of each metric.
PAPER_RESOLUTION = {"pdf": config.EXP1_PDF_RESOLUTION, "cdf": config.EXP1_CDF_RESOLUTION}


def add_verdicts(levels: pd.DataFrame) -> pd.DataFrame:
    """Verdicts of the asymptotic PDF and of the simulated CDF against Figs. 2-3."""
    for metric, computed in (("pdf", "gamma_pdf"), ("cdf", "simulated_cdf")):
        levels[f"{metric}_verdict"] = [
            "" if pd.isna(paper) else verdict(value, paper, PAPER_RESOLUTION[metric])
            for value, paper in zip(levels[computed], levels[f"paper_{metric}"])
        ]
    return levels


def main() -> None:
    """Simulate both (L, n) configurations, then save moments, levels and figures."""
    rng = np.random.default_rng(config.SEED)
    summaries, levels = [], []
    for index, (length, n) in enumerate(config.EXP1_CONFIGS):
        indicators = efficient_market_indicators(config.EXP1_N_PATHS, n, rng)
        values = market_information(indicators, length)
        summaries.append(distribution_summary(values, length, n))
        levels.append(level_comparison(
            values, length, n, config.EXP1_REFERENCE_X[index],
            config.EXP1_PAPER_PDF[index], config.EXP1_PAPER_CDF[index],
        ))
        plot_distribution(
            values, length, n, config.EXP1_BIN_WIDTH[index], config.EXP1_X_MAX[index],
            config.RESULTS_DIR / f"exp1_distribution_L{length}_n{n}.png",
        )
    save_table(pd.DataFrame(summaries), "exp1_summary")
    save_table(add_verdicts(pd.concat(levels, ignore_index=True)), "exp1_levels")


if __name__ == "__main__":
    main()
