"""
AlphaDesk Valuation Engine
Multi-factor valuation scoring inspired by TipRanks + SimplyWall.St methodology.
Each stock gets an AlphaScore (0-100) based on weighted dimensions.
"""
import numpy as np
from config import VALUATION_WEIGHTS, VALUATION_PASS_THRESHOLD
from utils import log, timed


def _score_analyst_consensus(stock: dict) -> float:
    """Score based on analyst price target upside (0-100)."""
    price = stock.get("price")
    target = stock.get("target_mean")
    num_analysts = stock.get("num_analysts", 0)
    rec = stock.get("recommendation", "none")

    if not price or not target or price <= 0:
        return 30  # Neutral if no data

    upside = ((target - price) / price) * 100

    # Base score from upside
    if upside >= 30:
        score = 95
    elif upside >= 20:
        score = 85
    elif upside >= 10:
        score = 70
    elif upside >= 5:
        score = 55
    elif upside >= 0:
        score = 40
    else:
        score = max(10, 40 + upside)  # Downside penalizes

    # Boost for strong buy consensus
    rec_boost = {
        "strongBuy": 10, "strong_buy": 10,
        "buy": 5,
        "hold": 0,
        "sell": -10,
        "strongSell": -20, "strong_sell": -20,
    }
    score += rec_boost.get(rec, 0)

    # Analyst coverage boost (more analysts = higher confidence)
    if num_analysts >= 20:
        score += 5
    elif num_analysts >= 10:
        score += 2
    elif num_analysts < 3:
        score -= 5

    return max(0, min(100, score))


def _score_pe_valuation(stock: dict, sector_median_pe: float = 20) -> float:
    """Score based on Forward PE relative to sector median (0-100)."""
    fpe = stock.get("forward_pe")
    tpe = stock.get("trailing_pe")

    pe = fpe if fpe and fpe > 0 else (tpe if tpe and tpe > 0 else None)

    if pe is None:
        return 40  # Neutral

    # Lower PE relative to sector = higher score
    ratio = pe / sector_median_pe if sector_median_pe > 0 else 1

    if ratio <= 0.5:
        return 95   # Very cheap
    elif ratio <= 0.75:
        return 80
    elif ratio <= 1.0:
        return 65   # At sector median
    elif ratio <= 1.25:
        return 50
    elif ratio <= 1.5:
        return 35
    else:
        return 20   # Expensive


def _score_growth_value(stock: dict) -> float:
    """Score PEG ratio — growth at a reasonable price (0-100)."""
    peg = stock.get("peg_ratio")

    if peg is None or peg <= 0:
        return 40

    if peg <= 0.5:
        return 95   # Deep value growth
    elif peg <= 1.0:
        return 80   # Fair value
    elif peg <= 1.5:
        return 60
    elif peg <= 2.0:
        return 40
    elif peg <= 3.0:
        return 25
    else:
        return 10   # Overpriced growth


def _score_balance_sheet(stock: dict) -> float:
    """Score financial health — D/E ratio, current ratio, FCF (0-100)."""
    de = stock.get("debt_to_equity")
    cr = stock.get("current_ratio")
    fcf = stock.get("free_cash_flow")

    score = 50  # Base

    # Debt-to-equity
    if de is not None:
        if de < 30:
            score += 20
        elif de < 80:
            score += 10
        elif de < 150:
            score += 0
        elif de < 300:
            score -= 10
        else:
            score -= 20

    # Current ratio
    if cr is not None:
        if cr >= 2.0:
            score += 15
        elif cr >= 1.5:
            score += 10
        elif cr >= 1.0:
            score += 0
        else:
            score -= 15

    # Free cash flow positive
    if fcf is not None:
        if fcf > 0:
            score += 10
        else:
            score -= 10

    return max(0, min(100, score))


def _score_profitability(stock: dict) -> float:
    """Score earnings quality — ROE, margins, growth (0-100)."""
    roe = stock.get("return_on_equity")
    pm = stock.get("profit_margin")
    eg = stock.get("earnings_growth")
    rg = stock.get("revenue_growth")

    score = 45

    if roe is not None:
        if roe > 0.25:
            score += 15
        elif roe > 0.15:
            score += 10
        elif roe > 0.08:
            score += 5
        elif roe < 0:
            score -= 15

    if pm is not None:
        if pm > 0.20:
            score += 10
        elif pm > 0.10:
            score += 5
        elif pm < 0:
            score -= 15

    if eg is not None:
        if eg > 0.20:
            score += 10
        elif eg > 0.05:
            score += 5
        elif eg < -0.10:
            score -= 10

    if rg is not None:
        if rg > 0.15:
            score += 5
        elif rg > 0.05:
            score += 2

    return max(0, min(100, score))


def _score_technical(stock: dict) -> float:
    """
    Score technical setup using moving averages (0-100).
    Uses 50-day and 200-day averages from yfinance info.
    """
    price = stock.get("price")
    sma50 = stock.get("fifty_day_avg")
    sma200 = stock.get("two_hundred_day_avg")
    high52 = stock.get("fifty_two_week_high")
    low52 = stock.get("fifty_two_week_low")

    if not price:
        return 50

    score = 50

    # Price vs 50-day SMA
    if sma50 and sma50 > 0:
        pct_from_50 = ((price - sma50) / sma50) * 100
        if -5 <= pct_from_50 <= 0:
            score += 15  # Just pulled back to support — ideal
        elif 0 < pct_from_50 <= 5:
            score += 10
        elif pct_from_50 > 10:
            score -= 5   # Extended
        elif pct_from_50 < -10:
            score -= 10  # Broken down

    # Price vs 200-day SMA
    if sma200 and sma200 > 0:
        if price > sma200:
            score += 10  # Uptrend
        else:
            score -= 10  # Downtrend

    # Golden cross check
    if sma50 and sma200 and sma50 > sma200:
        score += 5

    # Distance from 52-week low (closer to low = more upside potential)
    if high52 and low52 and high52 > low52:
        range_pct = (price - low52) / (high52 - low52) * 100
        if range_pct < 30:
            score += 10  # Near 52-week low
        elif range_pct > 90:
            score -= 5   # Near 52-week high

    return max(0, min(100, score))


def _score_macro_alignment(stock: dict, macro_context: dict = None) -> float:
    """Score sector alignment with current macro conditions (0-100)."""
    if not macro_context:
        return 55  # Neutral without macro data

    sector = stock.get("sector", "")
    vix_regime = macro_context.get("vix_regime", "MEDIUM")
    rate_trend = macro_context.get("rate_trend", "stable")  # rising, falling, stable

    score = 50

    # Defensive sectors do better in high vol / rising rates
    defensive = ["Consumer Defensive", "Utilities", "Healthcare"]
    cyclical = ["Technology", "Consumer Cyclical", "Industrials", "Financials"]
    rate_sensitive = ["Real Estate", "Utilities"]

    if vix_regime == "HIGH":
        if sector in defensive:
            score += 15
        elif sector in cyclical:
            score -= 10
    elif vix_regime == "LOW":
        if sector in cyclical:
            score += 10

    if rate_trend == "rising":
        if sector in rate_sensitive:
            score -= 10
        if sector == "Financials":
            score += 10
    elif rate_trend == "falling":
        if sector in rate_sensitive:
            score += 10

    return max(0, min(100, score))


def _score_insider_short(stock: dict) -> float:
    """Score short interest and insider activity (0-100)."""
    short_pct = stock.get("short_pct_float")

    score = 55

    if short_pct is not None:
        if short_pct < 0.02:
            score += 15   # Very low short interest — bullish
        elif short_pct < 0.05:
            score += 5
        elif short_pct > 0.15:
            score -= 15   # Heavy short pressure
        elif short_pct > 0.10:
            score -= 5

    return max(0, min(100, score))


def _get_sector_median_pe(stocks: list[dict], target_sector: str) -> float:
    """Calculate median forward PE for a given sector."""
    sector_pes = [
        s["forward_pe"] for s in stocks
        if s.get("sector") == target_sector
        and s.get("forward_pe") is not None
        and s["forward_pe"] > 0
    ]
    if sector_pes:
        return float(np.median(sector_pes))
    return 20.0  # Default market median


@timed
def score_stocks(stocks: list[dict], macro_context: dict = None) -> list[dict]:
    """
    Score all stocks and add AlphaScore + dimension breakdown.
    Returns sorted list with scoring details.
    """
    log.info(f"📊 Scoring {len(stocks)} stocks...")

    scored = []
    for stock in stocks:
        sector_pe = _get_sector_median_pe(stocks, stock.get("sector", ""))

        dimensions = {
            "analyst_consensus": _score_analyst_consensus(stock),
            "pe_valuation": _score_pe_valuation(stock, sector_pe),
            "growth_value": _score_growth_value(stock),
            "balance_sheet": _score_balance_sheet(stock),
            "profitability": _score_profitability(stock),
            "technical": _score_technical(stock),
            "macro_alignment": _score_macro_alignment(stock, macro_context),
            "insider_short": _score_insider_short(stock),
        }

        # Weighted composite score
        alpha_score = sum(
            dimensions[dim] * VALUATION_WEIGHTS[dim]
            for dim in dimensions
        )

        stock["alpha_score"] = round(alpha_score, 1)
        stock["score_breakdown"] = {k: round(v, 1) for k, v in dimensions.items()}
        stock["upside_pct"] = round(
            ((stock.get("target_mean", stock["price"]) - stock["price"]) / stock["price"]) * 100, 1
        ) if stock.get("target_mean") and stock["price"] else 0

        scored.append(stock)

    # Sort by AlphaScore descending
    scored.sort(key=lambda x: x["alpha_score"], reverse=True)

    passed = [s for s in scored if s["alpha_score"] >= VALUATION_PASS_THRESHOLD]
    log.info(f"✅ {len(passed)} stocks passed valuation threshold (≥{VALUATION_PASS_THRESHOLD})")

    return scored


def get_candidates(scored_stocks: list[dict]) -> list[dict]:
    """Filter to stocks passing the valuation threshold and not in earnings blackout."""
    candidates = [
        s for s in scored_stocks
        if s["alpha_score"] >= VALUATION_PASS_THRESHOLD
        and not s.get("earnings_blackout", False)
    ]
    log.info(f"🎯 {len(candidates)} candidates after blackout filter")
    return candidates


if __name__ == "__main__":
    from scanner import scan_universe
    stocks = scan_universe(["AAPL", "MSFT", "GOOGL", "NVDA", "JPM", "XOM", "KO", "PG"])
    scored = score_stocks(stocks)
    for s in scored[:5]:
        log.info(f"  {s['ticker']}: AlphaScore={s['alpha_score']} | {s['score_breakdown']}")
