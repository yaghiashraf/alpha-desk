"""
AlphaDesk Stock Scanner
Fetches S&P 500 universe and collects fundamental data via yfinance.
"""
import pandas as pd
import yfinance as yf
import time
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import (
    MIN_MARKET_CAP, MIN_AVG_VOLUME, EXCLUDE_SECTORS,
    EARNINGS_BLACKOUT_DAYS, SP500_URL
)
from utils import log, timed, safe_get


def fetch_sp500_tickers() -> list[str]:
    """Fetch current S&P 500 constituent tickers from Wikipedia."""
    try:
        tables = pd.read_html(SP500_URL)
        df = tables[0]
        tickers = df["Symbol"].str.replace(".", "-", regex=False).tolist()
        log.info(f"📋 Fetched {len(tickers)} S&P 500 tickers")
        return tickers
    except Exception as e:
        log.error(f"❌ Failed to fetch S&P 500 list: {e}")
        # Fallback to a curated list of liquid large-caps
        return _fallback_tickers()


def _fallback_tickers() -> list[str]:
    """Fallback ticker list if Wikipedia fetch fails."""
    return [
        "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "BRK-B",
        "UNH", "JNJ", "V", "XOM", "JPM", "PG", "MA", "HD", "CVX", "MRK",
        "ABBV", "LLY", "PEP", "KO", "COST", "AVGO", "TMO", "MCD", "WMT",
        "CSCO", "ACN", "ABT", "DHR", "NEE", "LIN", "TXN", "PM", "UNP",
        "RTX", "LOW", "HON", "AMGN", "IBM", "CAT", "GS", "BA", "BLK",
        "DE", "SBUX", "MDLZ", "ADI", "ISRG", "GILD", "MMC", "SYK",
        "ADP", "CI", "REGN", "ZTS", "SO", "DUK", "CL", "CME", "PLD",
        "INTC", "AMD", "QCOM", "AMAT", "MU", "LRCX", "KLAC", "SNPS",
        "CDNS", "PANW", "CRM", "NOW", "ADBE", "ORCL", "INTU", "PLTR",
    ]


def fetch_stock_data(ticker: str) -> dict | None:
    """Fetch fundamental data for a single ticker."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        if not info or info.get("regularMarketPrice") is None:
            return None

        market_cap = safe_get(info, "marketCap", 0)
        avg_volume = safe_get(info, "averageVolume", 0)
        sector = safe_get(info, "sector", "Unknown")

        # ── Pre-filters ──
        if market_cap < MIN_MARKET_CAP:
            return None
        if avg_volume < MIN_AVG_VOLUME:
            return None
        if sector in EXCLUDE_SECTORS:
            return None

        # Check for upcoming earnings (blackout period)
        has_earnings_soon = _check_earnings_proximity(stock)

        data = {
            "ticker": ticker,
            "name": safe_get(info, "shortName", ticker),
            "sector": sector,
            "industry": safe_get(info, "industry", "Unknown"),
            "price": safe_get(info, "regularMarketPrice"),
            "market_cap": market_cap,
            "avg_volume": avg_volume,

            # ── Valuation Metrics ──
            "trailing_pe": safe_get(info, "trailingPE"),
            "forward_pe": safe_get(info, "forwardPE"),
            "peg_ratio": safe_get(info, "pegRatio"),
            "price_to_book": safe_get(info, "priceToBook"),
            "price_to_sales": safe_get(info, "priceToSalesTrailing12Months"),
            "ev_to_ebitda": safe_get(info, "enterpriseToEbitda"),

            # ── Analyst Data ──
            "target_mean": safe_get(info, "targetMeanPrice"),
            "target_median": safe_get(info, "targetMedianPrice"),
            "target_high": safe_get(info, "targetHighPrice"),
            "target_low": safe_get(info, "targetLowPrice"),
            "recommendation": safe_get(info, "recommendationKey", "none"),
            "num_analysts": safe_get(info, "numberOfAnalystOpinions", 0),

            # ── Financial Health ──
            "debt_to_equity": safe_get(info, "debtToEquity"),
            "current_ratio": safe_get(info, "currentRatio"),
            "free_cash_flow": safe_get(info, "freeCashflow"),
            "return_on_equity": safe_get(info, "returnOnEquity"),
            "profit_margin": safe_get(info, "profitMargins"),
            "operating_margin": safe_get(info, "operatingMargins"),
            "revenue_growth": safe_get(info, "revenueGrowth"),
            "earnings_growth": safe_get(info, "earningsGrowth"),

            # ── Other ──
            "dividend_yield": safe_get(info, "dividendYield"),
            "short_pct_float": safe_get(info, "shortPercentOfFloat"),
            "beta": safe_get(info, "beta"),
            "fifty_two_week_high": safe_get(info, "fiftyTwoWeekHigh"),
            "fifty_two_week_low": safe_get(info, "fiftyTwoWeekLow"),
            "fifty_day_avg": safe_get(info, "fiftyDayAverage"),
            "two_hundred_day_avg": safe_get(info, "twoHundredDayAverage"),

            # ── Flags ──
            "has_options": safe_get(info, "options") is not None or True,
            "earnings_blackout": has_earnings_soon,
        }

        return data

    except Exception as e:
        log.warning(f"⚠️  {ticker}: {e}")
        return None


def _check_earnings_proximity(stock) -> bool:
    """Check if earnings are within the blackout window."""
    try:
        cal = stock.calendar
        if cal is not None and not cal.empty if hasattr(cal, 'empty') else cal:
            if isinstance(cal, dict):
                earnings_date = cal.get("Earnings Date", [None])[0]
            else:
                earnings_date = None
            if earnings_date:
                days_to_earnings = (pd.Timestamp(earnings_date) - pd.Timestamp.now()).days
                return 0 <= days_to_earnings <= EARNINGS_BLACKOUT_DAYS
    except Exception:
        pass
    return False


@timed
def scan_universe(tickers: list[str] = None, max_workers: int = 10) -> list[dict]:
    """
    Scan the stock universe and return fundamental data for qualifying stocks.
    Uses threading for parallel yfinance calls.
    """
    if tickers is None:
        tickers = fetch_sp500_tickers()

    log.info(f"🔍 Scanning {len(tickers)} stocks...")
    results = []
    failed = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(fetch_stock_data, t): t for t in tickers}
        for future in as_completed(futures):
            ticker = futures[future]
            try:
                data = future.result()
                if data:
                    results.append(data)
                else:
                    failed += 1
            except Exception as e:
                log.warning(f"⚠️  {ticker} failed: {e}")
                failed += 1

    log.info(f"✅ Scanned {len(results)} stocks ({failed} filtered/failed)")
    return results


if __name__ == "__main__":
    # Test with a small subset
    test_tickers = ["AAPL", "MSFT", "GOOGL", "NVDA", "JPM"]
    stocks = scan_universe(test_tickers)
    for s in stocks:
        log.info(f"  {s['ticker']}: ${s['price']} | PE={s['forward_pe']} | Target={s['target_mean']}")
