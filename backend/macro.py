"""
AlphaDesk Macro Indicators
Fetches FRED data for macro context (rates, yield curve, etc.).
"""
import requests
from config import FRED_API_KEY
from utils import log, timed


def _fred_latest(series_id: str) -> float | None:
    """Fetch the latest value for a FRED series."""
    try:
        url = "https://api.stlouisfed.org/fred/series/observations"
        params = {
            "series_id": series_id,
            "api_key": FRED_API_KEY,
            "file_type": "json",
            "sort_order": "desc",
            "limit": 5,
        }
        resp = requests.get(url, params=params, timeout=10)
        data = resp.json()
        observations = data.get("observations", [])
        for obs in observations:
            val = obs.get("value", ".")
            if val != ".":
                return float(val)
    except Exception as e:
        log.warning(f"⚠️  FRED {series_id}: {e}")
    return None


@timed
def fetch_macro_context() -> dict:
    """Fetch key macro indicators for the analyst team."""
    fed_rate = _fred_latest("FEDFUNDS")
    t10y = _fred_latest("DGS10")
    t2y = _fred_latest("DGS2")
    t10y3m = _fred_latest("T10Y3M")
    unemployment = _fred_latest("UNRATE")
    cpi = _fred_latest("CPIAUCSL")

    yield_spread = round(t10y - t2y, 2) if t10y and t2y else None

    # Rate trend heuristic
    if fed_rate is not None:
        if fed_rate >= 5.0:
            rate_trend = "elevated"
        elif fed_rate >= 3.0:
            rate_trend = "moderate"
        else:
            rate_trend = "low"
    else:
        rate_trend = "stable"

    result = {
        "fed_funds_rate": fed_rate,
        "treasury_10y": t10y,
        "treasury_2y": t2y,
        "yield_spread_10y2y": yield_spread,
        "yield_spread_10y3m": _fred_latest("T10Y3M"),
        "unemployment_rate": unemployment,
        "cpi_latest": cpi,
        "rate_trend": rate_trend,
        "yield_curve_inverted": yield_spread is not None and yield_spread < 0,
        "summary": _macro_summary(fed_rate, yield_spread, rate_trend),
    }

    log.info(f"🏛️  Macro: FFR={fed_rate}% | 10Y-2Y={yield_spread}bp | Trend={rate_trend}")
    return result


def _macro_summary(rate, spread, trend) -> str:
    parts = []
    if rate:
        parts.append(f"Fed Funds at {rate}%")
    if spread is not None:
        status = "inverted" if spread < 0 else "positive"
        parts.append(f"yield curve {status} ({spread}%)")
    parts.append(f"rate environment is {trend}")
    return ". ".join(parts) + "."
