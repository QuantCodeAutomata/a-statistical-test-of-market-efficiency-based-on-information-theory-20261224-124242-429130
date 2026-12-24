"""Exp. 4: test of market efficiency on CAC 40, Russell 2000, Perficient and BTC/USD in 2021 (Fig. 6)."""

import pandas as pd

from data.data_loader import load_bars
from src import config
from src.asymptotics import confidence_thresholds, p_value
from src.evaluation import save_table, verdict
from src.market_test import efficiency_test, rolling_information, summarize_test
from src.plotting import plot_information


def run_asset(symbol: str, source: str) -> tuple[pd.DataFrame, pd.Series, dict]:
    """Rolling test of one asset on its 2021 closes, the closes and a description of the data."""
    bars, details = load_bars(symbol, config.EXP4_START, config.EXP4_END, source)
    table = efficiency_test(
        bars["close"], config.EXP4_WINDOW, config.EXP4_LENGTH, config.EXP4_CONFIDENCE_LEVELS
    )
    data = {
        "symbol": symbol,
        "data_source": details.get("data_source"),
        "price_days": len(bars),
        "first_day": bars.index[0].date().isoformat(),
        "last_day": bars.index[-1].date().isoformat(),
        "weekend_days": int((bars.index.dayofweek >= 5).sum()),
        "unchanged_closes": int(bars["close"].diff().eq(0).sum()),
    }
    return table, bars["close"], data


def rejection_rows(name: str, table: pd.DataFrame, paper: tuple[float | None, ...]) -> list[dict]:
    """Rejection share of one asset at each confidence level against Sec. 4."""
    summary = summarize_test(table, config.EXP4_CONFIDENCE_LEVELS)
    rows = []
    for level, paper_share in zip(config.EXP4_CONFIDENCE_LEVELS, paper, strict=True):
        share = summary[f"rejected_{level}_pct"]
        rows.append({
            "asset": name,
            "confidence": level,
            "rejected_pct": share,
            "paper_pct": paper_share,
            "verdict": "" if paper_share is None
            else verdict(share, paper_share, config.EXP4_SHARE_RESOLUTION),
        })
    return rows


def sensitivity_rows(name: str, table: pd.DataFrame, closes: pd.Series) -> list[dict]:
    """Rejection shares under the other readings of n in the estimator of Sec. 4.

    `p = n_i / n` divides the prefix counts by the window length instead of the number of
    (prefix, suffix) pairs; `n pairs` uses a window of n + L returns, hence n pairs.
    """
    window, length = config.EXP4_WINDOW, config.EXP4_LENGTH
    variants = {
        "baseline: p = n_i / (n - L)": table["information"],
        "p = n_i / n": table["information"] * (window - length) / window,
        "n pairs": rolling_information(closes, window + length, length),
    }
    rows = []
    for variant, information in variants.items():
        p_values = p_value(information.to_numpy(), length, window)
        row = {"asset": name, "variant": variant, "dates": len(information)}
        for level in config.EXP4_CONFIDENCE_LEVELS:
            row[f"rejected_{level}_pct"] = 100.0 * float((p_values < 1 - level).mean())
        rows.append(row)
    return rows


def ranking_rows(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Mean information of CAC 40 and Perficient over the sub-periods compared in Sec. 4."""
    rows = []
    for label, first, last in config.EXP4_RANKING_PERIODS:
        means = {
            name: tables[name].loc[first:last, "information"].mean()
            for name in ("CAC 40", "Perficient")
        }
        rows.append({
            "period": label,
            "cac40_mean_information": means["CAC 40"],
            "perficient_mean_information": means["Perficient"],
            "higher": max(means, key=means.get),
        })
    return pd.DataFrame(rows)


def main() -> None:
    """Run the four assets, save aggregate tables and the four-panel figure."""
    tables, data_rows, summaries, shares, sensitivity = {}, [], [], [], []
    for (name, symbol, source), paper, paper_first in zip(
        config.EXP4_ASSETS, config.EXP4_PAPER_REJECTION, config.EXP4_PAPER_FIRST_DATE, strict=True
    ):
        table, closes, data = run_asset(symbol, source)
        tables[name] = table
        sensitivity += sensitivity_rows(name, table, closes)
        data_rows.append({"asset": name, **data})
        first = table.index[0].date().isoformat()
        summaries.append({
            "asset": name,
            **summarize_test(table, config.EXP4_CONFIDENCE_LEVELS),
            "first_estimate": first,
            "paper_first_estimate": paper_first,
        })
        shares += rejection_rows(name, table, paper)

    name, symbol, source = config.EXP4_SOURCE_CHECK
    check_table, check_closes, check_data = run_asset(symbol, source)
    sensitivity += sensitivity_rows(name, check_table, check_closes)
    data_rows.append({"asset": name, **check_data})
    summaries.append({
        "asset": name,
        **summarize_test(check_table, config.EXP4_CONFIDENCE_LEVELS),
        "first_estimate": check_table.index[0].date().isoformat(),
    })

    thresholds = confidence_thresholds(
        config.EXP4_CONFIDENCE_LEVELS, config.EXP4_LENGTH, config.EXP4_WINDOW
    )
    save_table(pd.DataFrame({
        "confidence": config.EXP4_CONFIDENCE_LEVELS,
        "threshold_bits": thresholds,
        "paper_line": config.EXP4_PAPER_THRESHOLDS,
        "verdict": [verdict(v, p) for v, p in zip(thresholds, config.EXP4_PAPER_THRESHOLDS)],
    }), "exp4_thresholds")
    save_table(pd.DataFrame(data_rows), "exp4_data")
    save_table(pd.DataFrame(summaries), "exp4_summary")
    save_table(pd.DataFrame(shares), "exp4_rejections")
    save_table(pd.DataFrame(sensitivity), "exp4_sensitivity")
    save_table(ranking_rows(tables), "exp4_ranking")
    plot_information(
        {name: table["information"] for name, table in tables.items()},
        thresholds, config.EXP4_CONFIDENCE_LEVELS, config.RESULTS_DIR / "exp4_information.png",
    )


if __name__ == "__main__":
    main()
