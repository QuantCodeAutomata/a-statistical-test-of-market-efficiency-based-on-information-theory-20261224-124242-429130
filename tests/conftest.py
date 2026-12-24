"""Shared fixtures; market-data tests use a reduced slice loaded once per session."""

import os

import pandas as pd
import pytest
from dotenv import load_dotenv

from data.data_loader import load_bars

SLICE_START = "2021-01-01"
SLICE_END = "2021-06-30"
SLICE_ASSETS = {"CAC 40": ("^FCHI", "yahoo"), "Perficient": ("PRFT", "massive")}


def pytest_configure(config: pytest.Config) -> None:
    """Register the marker of the tests that need market data."""
    config.addinivalue_line("markers", "market_data: needs the market-data API keys")


@pytest.fixture(scope="session")
def market_slice(request: pytest.FixtureRequest) -> dict[str, pd.DataFrame]:
    """Daily bars of two assets over half a year, cached in the pytest cache."""
    load_dotenv()
    missing = [k for k in ("DATALOADER_API_KEY", "MASSIVE_API_KEY") if not os.environ.get(k)]
    if missing:
        pytest.skip(f"market data needs {', '.join(missing)}")
    cache_dir = request.config.cache.mkdir("market_slice")
    slices = {}
    for name, (symbol, source) in SLICE_ASSETS.items():
        path = cache_dir / f"{name.replace(' ', '_')}_{SLICE_START}_{SLICE_END}.csv"
        if not path.exists():
            bars, _ = load_bars(symbol, SLICE_START, SLICE_END, source, use_cache=False)
            bars.to_csv(path)
        slices[name] = pd.read_csv(path, index_col="date", parse_dates=["date"])
    return slices
