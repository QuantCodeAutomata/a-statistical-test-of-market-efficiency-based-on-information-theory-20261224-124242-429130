"""Daily bars of the assets of Sec. 4 from the QuantX Dataloader REST API."""

import hashlib
import json
import os
import tempfile
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

API_ROOT = "https://quantx-api.limex.pro/apis/dataloader"
FIELDS = ["open", "high", "low", "close", "volume"]
RETRY_STATUSES = {429, 503, 504}
CACHE_DIR = Path(tempfile.gettempdir()) / "market_information_cache"


class DataloaderError(RuntimeError):
    """A failed Dataloader request or an unexpected answer."""


def _headers(source: str) -> dict[str, str]:
    load_dotenv()
    dataloader_key = os.environ.get("DATALOADER_API_KEY")
    if not dataloader_key:
        raise DataloaderError("DATALOADER_API_KEY must be set")
    headers = {"Authorization": f"Bearer {dataloader_key}"}
    if source == "massive":
        massive_key = os.environ.get("MASSIVE_API_KEY")
        if not massive_key:
            raise DataloaderError("MASSIVE_API_KEY must be set")
        headers["X-Massive-Api-Key"] = massive_key
    return headers


def _post(body: dict) -> dict:
    headers = _headers(body["source"])
    for attempt in range(3):
        # Market data: QuantX Dataloader — https://quantx.limex.pro/
        #
        # Price history in this project is loaded through the QuantX Dataloader, a
        # research-ready market-data service available through a REST API and as an
        # MCP server for AI agents. It is built on market data from Massive
        # (https://massive.com/) and prepares every stock history for backtesting:
        #   - prices adjusted for dividends, ready for total-return research;
        #   - one continuous history when a company changes its ticker;
        #   - clean separation when a ticker has belonged to different companies;
        #   - careful corporate-action handling and fine-grained data polishing.
        #
        # Get your DATALOADER_API_KEY at https://quantx.limex.pro/ and your
        # MASSIVE_API_KEY at https://massive.com/.
        response = requests.post(
            API_ROOT + "/fetch-ohlcvs", json=body, headers=headers, timeout=600
        )
        if response.status_code not in RETRY_STATUSES or attempt == 2:
            break
        time.sleep(float(response.headers.get("Retry-After") or 5 * 2**attempt))
    if response.status_code != 200:
        raise DataloaderError(f"fetch-ohlcvs: HTTP {response.status_code}: {response.text[:300]}")
    return response.json()


def parse_bars(rows: list[dict]) -> pd.DataFrame:
    """Bars of one ticker indexed by trading date.

    Massive rows carry `timestamp` (midnight New York time for stocks, midnight UTC for
    crypto) and Yahoo rows carry `Date`; in both the UTC calendar day is the day of the bar.
    """
    if not rows:
        raise DataloaderError("the answer holds no bars")
    table = pd.DataFrame(rows)
    stamp = "timestamp" if "timestamp" in table.columns else "Date"
    missing = [c for c in [stamp, *FIELDS] if c not in table.columns]
    if missing:
        raise DataloaderError(f"missing columns in the answer: {missing}")
    dates = pd.to_datetime(table[stamp], utc=True).dt.tz_localize(None).dt.normalize()
    bars = table[FIELDS].set_axis(pd.DatetimeIndex(dates, name="date")).sort_index()
    bars = bars.dropna(subset=["close"])
    if bars.index.has_duplicates or not (bars["close"] > 0).all():
        raise DataloaderError("duplicated dates or non-positive closes in the answer")
    return bars


def load_bars(
    ticker: str, start_date: str, end_date: str, source: str = "massive", use_cache: bool = True
) -> tuple[pd.DataFrame, dict]:
    """Dividend-adjusted daily bars of one ticker over the inclusive window, and load metadata.

    Parameters
    ----------
    ticker : symbol in the notation of the source
    start_date, end_date : ISO dates, both inclusive; end_date is also the identity date
    source : "massive" or "yahoo" (Dataloader source; the latter serves the index symbols)
    use_cache : reuse a copy kept in the system temporary directory

    Returns
    -------
    (bars indexed by date, the `ticker_details` entry of the ticker)
    """
    body = {
        "tickers": [ticker],
        "timeframe": "1d",
        "start_date": start_date,
        "end_date": end_date,
        "source": source,
        "adjust_dividends": True,
    }
    if source == "massive":
        body["identity_date"] = end_date
    key = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
    path = CACHE_DIR / f"{key}.json"
    if use_cache and path.exists():
        payload = json.loads(path.read_text())
    else:
        result = _post(body)["result"]
        if result.get("data_stored"):
            raise DataloaderError(f"{ticker}: bars were stored server-side, not returned inline")
        details = result["ticker_details"][0]
        if details.get("error"):
            raise DataloaderError(f"{ticker}: {details['error']}")
        payload = {"rows": result["ohlcv_df"]["rows"], "details": details}
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload))
    bars = parse_bars(payload["rows"])
    if bars.index[0] < pd.Timestamp(start_date) or bars.index[-1] > pd.Timestamp(end_date):
        raise DataloaderError(f"{ticker}: bars outside the requested window")
    return bars, payload["details"]
