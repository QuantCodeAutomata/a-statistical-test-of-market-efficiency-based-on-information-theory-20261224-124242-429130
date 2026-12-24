"""Static figures reproducing Figs. 1-4 and 6 of the paper (matplotlib)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.asymptotics import information_distribution  # noqa: E402


def _save(figure: plt.Figure, path: Path) -> None:
    path.parent.mkdir(exist_ok=True)
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def plot_distribution(
    values: np.ndarray, length: int, n: int, bin_width: float, x_max: float, path: Path
) -> None:
    """PDF and CDF of simulated estimates (grey) with the gamma law (black), Figs. 2-3."""
    law = information_distribution(length, n)
    x = np.linspace(0.0, x_max, 1000)
    figure, (pdf_axis, cdf_axis) = plt.subplots(1, 2, figsize=(11, 4))
    edges = np.arange(0.0, max(x_max, values.max()) + bin_width, bin_width)
    pdf_axis.hist(values, bins=edges, density=True, color="0.7", label="simulated")
    pdf_axis.plot(x, law.pdf(x), color="black", label="asymptotic gamma")
    pdf_axis.set_ylabel("PDF")
    ordered = np.sort(values)
    cdf_axis.step(
        np.concatenate(([0.0], ordered)),
        np.arange(len(ordered) + 1) / len(ordered),
        where="post", color="0.6", linewidth=2.0, label="simulated",
    )
    cdf_axis.plot(x, law.cdf(x), color="black", linewidth=1.0, label="asymptotic gamma")
    cdf_axis.set_ylabel("CDF")
    for axis in (pdf_axis, cdf_axis):
        axis.set_xlim(0.0, x_max)
        axis.set_xlabel("estimated market information (bits)")
        axis.legend()
    figure.suptitle(rf"$\hat I^{{{length + 1}}}$ under market efficiency, n = {n}")
    _save(figure, path)


def plot_ks(
    n_grid: np.ndarray,
    statistics: np.ndarray,
    critical: np.ndarray,
    alphas: tuple[float, ...],
    paper_statistics: tuple[float, ...],
    band: tuple[np.ndarray, np.ndarray],
    path: Path,
) -> None:
    """KS statistic against n with the critical values as dashed lines, Fig. 4."""
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.fill_between(n_grid, *band, color="0.9", label="95% range over replications")
    axis.plot(n_grid, statistics, "o-", color="black", label="this replication")
    axis.plot(n_grid, paper_statistics, "x", color="tab:red", label="read from Fig. 4")
    for value, alpha, shade in zip(critical, alphas, ("0.6", "0.4", "0.2"), strict=True):
        axis.axhline(value, linestyle="--", color=shade, label=f"critical value, p = {alpha:g}")
    axis.set_xlabel("number of observations n")
    axis.set_ylabel("Kolmogorov-Smirnov statistic")
    axis.set_title(r"Distance of simulated $\hat I^2$ to Gamma(1, 1/(n ln 2))")
    axis.set_ylim(bottom=0.0)
    axis.legend()
    _save(figure, path)


def plot_bounds(
    n_values: np.ndarray,
    bounds: dict[float, np.ndarray],
    marks: np.ndarray,
    paper: dict[float, tuple[float | None, ...]],
    path: Path,
) -> None:
    """Asymptotic bound of |R(t, n_j)| for each q, linear and log-log scales, Fig. 1."""
    figure, (linear, logarithmic) = plt.subplots(1, 2, figsize=(11, 4))
    for q, values in bounds.items():
        read = np.array([np.nan if v is None else v for v in paper[q]])
        for axis in (linear, logarithmic):
            line, = axis.plot(n_values, values, label=f"q = {q}")
            axis.plot(marks, read, "x", color=line.get_color())
    linear.set_ylim(0.0, 1.0)
    logarithmic.set_xscale("log")
    logarithmic.set_yscale("log")
    for axis in (linear, logarithmic):
        axis.set_xlabel(r"$n_j$")
        axis.set_ylabel(r"bound of $|R(t, n_j)|$")
        axis.legend(title="lines: Eq. 10; crosses: Fig. 1")
    figure.suptitle(r"Theorem 2 error bound, $p_j^L = 1/2$, $t = 1$")
    _save(figure, path)


def plot_information(
    series: dict[str, pd.Series], thresholds: np.ndarray, levels: tuple[float, ...], path: Path
) -> None:
    """Rolling market information per asset with the rejection thresholds, Fig. 6."""
    figure, axes = plt.subplots(2, 2, figsize=(12, 7), sharey=True)
    for axis, (name, values) in zip(axes.flat, series.items(), strict=True):
        axis.plot(values.index, values.to_numpy(), color="black", linewidth=1.0)
        for value, level, shade in zip(thresholds, levels, ("0.7", "0.55", "0.4"), strict=True):
            axis.axhline(value, color=shade, linewidth=1.2, label=f"{100 * level:g}%")
        axis.set_title(name)
        axis.set_ylabel(r"$\hat I^2$ (bits)")
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
        axis.set_xlabel("2021")
    axes[0, 0].legend(title="rejection thresholds")
    _save(figure, path)
