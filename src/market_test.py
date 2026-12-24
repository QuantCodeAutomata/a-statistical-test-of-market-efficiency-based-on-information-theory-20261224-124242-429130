"""Rolling statistical test of market efficiency (Sec. 3.3 and Sec. 4)."""

import numpy as np
import pandas as pd

from src.asymptotics import p_value
from src.estimator import market_information


def increase_indicators(prices: pd.Series) -> pd.Series:
    """X_t = 1{P_t - P_{t-1} > 0} (Sec. 2); a flat or negative change gives 0."""
    if prices.isna().any() or (prices <= 0).any():
        raise ValueError("prices must be positive and complete")
    if not prices.index.is_monotonic_increasing or prices.index.has_duplicates:
        raise ValueError("prices must be indexed by strictly increasing dates")
    return (prices.diff().iloc[1:] > 0).astype(np.int8)


def rolling_information(prices: pd.Series, window: int, length: int) -> pd.Series:
    """I^{L+1} at each date from the last `window` observed price returns (Sec. 4).

    The value dated t uses the returns up to and including t only.
    """
    indicators = increase_indicators(prices)
    if len(indicators) < window:
        raise ValueError(f"{len(indicators)} returns are fewer than the window of {window}")
    windows = np.lib.stride_tricks.sliding_window_view(indicators.to_numpy(), window)
    return pd.Series(market_information(windows, length), index=indicators.index[window - 1 :])


def efficiency_test(
    prices: pd.Series, window: int, length: int, levels: tuple[float, ...]
) -> pd.DataFrame:
    """Rolling test of the EMH for one asset.

    Returns a table indexed by date with columns `information`, `p_value` and one boolean
    column `reject_<level>` per confidence level (rejection when p < 1 - level).
    """
    information = rolling_information(prices, window, length)
    p_values = p_value(information.to_numpy(), length, window)
    table = pd.DataFrame({"information": information, "p_value": p_values}, index=information.index)
    for level in levels:
        table[f"reject_{level}"] = table["p_value"] < 1 - level
    return table


def summarize_test(table: pd.DataFrame, levels: tuple[float, ...]) -> dict[str, float]:
    """Aggregate metrics of one asset: number of dates, mean and extreme information, rejection shares (%)."""
    summary: dict[str, float] = {
        "dates": int(len(table)),
        "mean_information": float(table["information"].mean()),
        "min_information": float(table["information"].min()),
        "max_information": float(table["information"].max()),
    }
    for level in levels:
        summary[f"rejected_{level}_pct"] = 100.0 * float(table[f"reject_{level}"].mean())
    return summary
