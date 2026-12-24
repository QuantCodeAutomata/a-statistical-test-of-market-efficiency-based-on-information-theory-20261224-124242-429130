"""Experiment workflows: reduced Monte Carlo runs, the analytical bound and a market-data slice."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from exp import exp1_distribution, exp2_ks, exp3_bound, exp4_market
from src import config
from src.asymptotics import confidence_thresholds
from src.evaluation import level_comparison, verdict
from src.market_test import efficiency_test
from src.plotting import plot_information

LEVELS = config.EXP4_CONFIDENCE_LEVELS


@pytest.fixture
def results_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redirect the experiment outputs away from results/."""
    monkeypatch.setattr(config, "RESULTS_DIR", tmp_path)
    return tmp_path


@pytest.mark.parametrize(
    "value,paper,resolution,expected",
    [
        (60.0, 60.8, 0.05, "reproduced"),
        (0.0, 0.0, 0.05, "reproduced"),
        (0.02, 0.0, 0.05, "reproduced"),
        (1.9, 4.2, 0.05, "not reproduced"),
        (-1.0, 1.0, 0.0, "not reproduced"),
        (0.035, 0.050, 0.0005, "partially reproduced"),
    ],
)
def test_verdict_thresholds(value: float, paper: float, resolution: float, expected: str) -> None:
    assert verdict(value, paper, resolution) == expected


def test_level_comparison_keeps_unreadable_values_empty() -> None:
    table = level_comparison(np.array([0.0, 0.02]), 1, 100, (0.0, 0.01), (69.0, None), (None, 0.5))
    assert table["simulated_cdf"].tolist() == [0.5, 0.5]
    assert table["paper_pdf"].isna().tolist() == [False, True]


def test_exp1_reduced_run(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config, "EXP1_CONFIGS", ((1, 100), (2, 400)))
    monkeypatch.setattr(config, "EXP1_N_PATHS", 400)
    exp1_distribution.main()
    summary = pd.read_csv(results_dir / "exp1_summary.csv")
    assert summary["simulated_mean"].to_numpy() == pytest.approx(summary["gamma_mean"], rel=0.2)
    assert (summary["max_cdf_gap"] < 0.12).all()
    assert len(list(results_dir.glob("exp1_distribution_*.png"))) == 2


def test_exp2_reduced_run(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config, "EXP2_N_GRID", (20, 400))
    monkeypatch.setattr(config, "EXP2_PAPER_KS", (0.099, 0.025))
    monkeypatch.setattr(config, "EXP2_N_REPLICATIONS", 20)
    exp2_ks.main()
    table = pd.read_csv(results_dir / "exp2_ks.csv")
    assert table["replication_median"].iloc[0] > table["replication_median"].iloc[1]
    assert (table["replication_q025"] <= table["replication_q975"]).all()
    assert (results_dir / "exp2_ks.png").exists()


@pytest.mark.parametrize(
    "statistics,expected", [([0.1, 0.02, 0.01], 20.0), ([0.01, 0.01, 0.01], 10.0), ([0.1, 0.02, 0.09], np.nan)]
)
def test_exp2_validity_threshold(statistics: list[float], expected: float) -> None:
    threshold = exp2_ks.validity_threshold(np.array([10, 20, 40]), np.array(statistics), 0.04)
    assert threshold == pytest.approx(expected, nan_ok=True)


def test_exp3_run(results_dir: Path) -> None:
    exp3_bound.main()
    table = pd.read_csv(results_dir / "exp3_bounds.csv")
    assert (table.pivot(index="n_j", columns="q", values="bound").diff(axis=1).iloc[:, 1:] > 0).all(axis=None)
    rates = pd.read_csv(results_dir / "exp3_rates.csv")
    assert rates["fitted_exponent"].to_numpy() == pytest.approx(rates["theoretical_exponent"], abs=1e-5)
    assert (results_dir / "exp3_bounds.png").exists()


@pytest.mark.market_data
def test_exp4_on_a_market_slice(market_slice: dict[str, pd.DataFrame], results_dir: Path) -> None:
    window = 60
    tables = {}
    for name, bars in market_slice.items():
        assert len(bars) > 110 and bars.index.is_monotonic_increasing
        table = efficiency_test(bars["close"], window, 1, LEVELS)
        assert len(table) == len(bars) - window
        assert table["information"].between(0, 1).all()
        assert table["p_value"].between(0, 1).all()
        truncated = efficiency_test(bars["close"].iloc[:-20], window, 1, LEVELS)
        pd.testing.assert_frame_equal(truncated, table.iloc[:-20])
        tables[name] = table

    rows = exp4_market.rejection_rows("CAC 40", tables["CAC 40"], (60.8, 31.0, None))
    assert [row["rejected_pct"] for row in rows] == sorted((r["rejected_pct"] for r in rows), reverse=True)
    assert rows[-1]["verdict"] == ""
    plot_information(
        {f"{name} ({panel})": table["information"] for panel in (1, 2) for name, table in tables.items()},
        confidence_thresholds(LEVELS, 1, window), LEVELS, results_dir / "information.png",
    )
    assert (results_dir / "information.png").exists()


@pytest.mark.market_data
def test_exp4_sensitivity_on_a_market_slice(
    market_slice: dict[str, pd.DataFrame], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(config, "EXP4_WINDOW", 60)
    closes = market_slice["Perficient"]["close"]
    table = efficiency_test(closes, 60, 1, LEVELS)
    rows = exp4_market.sensitivity_rows("Perficient", table, closes)
    assert [row["dates"] for row in rows] == [len(table), len(table), len(table) - 1]
    assert rows[1]["rejected_0.95_pct"] <= rows[0]["rejected_0.95_pct"]
