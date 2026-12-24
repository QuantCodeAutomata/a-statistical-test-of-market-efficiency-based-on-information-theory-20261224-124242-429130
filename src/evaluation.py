"""Comparison of computed quantities with the values reported in the paper."""

from pathlib import Path

import numpy as np
import pandas as pd

from src import config
from src.asymptotics import information_distribution, ks_statistic

REPRODUCED = "reproduced"
PARTIAL = "partially reproduced"
NOT_REPRODUCED = "not reproduced"


def verdict(value: float, paper: float, resolution: float = 0.0) -> str:
    """Verdict of a computed value against the paper value.

    Reproduced within VERDICT_CLOSE (relative) or within the reading resolution of the
    paper value; not reproduced beyond VERDICT_MATERIAL or with the opposite sign.
    """
    gap = abs(value - paper)
    if gap <= max(config.VERDICT_CLOSE * abs(paper), resolution):
        return REPRODUCED
    if value * paper < 0 or gap > config.VERDICT_MATERIAL * abs(paper):
        return NOT_REPRODUCED
    return PARTIAL


def distribution_summary(values: np.ndarray, length: int, n: int) -> dict[str, float]:
    """Moments of simulated estimates against those of the asymptotic gamma law (Sec. 3.2.2)."""
    law = information_distribution(length, n)
    return {
        "L": length,
        "n": n,
        "trajectories": len(values),
        "simulated_mean": float(np.mean(values)),
        "gamma_mean": float(law.mean()),
        "simulated_std": float(np.std(values, ddof=1)),
        "gamma_std": float(law.std()),
        "simulated_q95": float(np.quantile(values, 0.95)),
        "gamma_q95": float(law.ppf(0.95)),
        "max_cdf_gap": ks_statistic(values, length, n),
    }


def level_comparison(
    values: np.ndarray,
    length: int,
    n: int,
    points: tuple[float, ...],
    paper_pdf: tuple[float | None, ...],
    paper_cdf: tuple[float | None, ...],
) -> pd.DataFrame:
    """Asymptotic PDF/CDF and simulated CDF at the points read from Figs. 2-3.

    One row per point; paper columns are empty where the figure cannot be read.
    """
    law = information_distribution(length, n)
    rows = []
    for x, pdf_read, cdf_read in zip(points, paper_pdf, paper_cdf, strict=True):
        rows.append({
            "L": length,
            "n": n,
            "information": x,
            "gamma_pdf": float(law.pdf(x)),
            "paper_pdf": pdf_read,
            "gamma_cdf": float(law.cdf(x)),
            "simulated_cdf": float(np.mean(values <= x)),
            "paper_cdf": cdf_read,
        })
    return pd.DataFrame(rows)


def save_table(table: pd.DataFrame, name: str) -> Path:
    """Write an aggregate table to results/<name>.csv and print it."""
    config.RESULTS_DIR.mkdir(exist_ok=True)
    path = config.RESULTS_DIR / f"{name}.csv"
    table.to_csv(path, index=False, float_format="%.6g")
    print(f"\n{name}\n{table.to_string(index=False)}")
    return path
