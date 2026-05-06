"""
AlphaDesk Options Scanner
Finds qualifying put contracts for cash-secured put selling.
Filters by DTE, delta, buffer, and ROC.
"""
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config import (
    MIN_DTE, MAX_DTE, MIN_BUFFER_PCT, MIN_ANNUALIZED_ROC,
    MIN_OPEN_INTEREST, MIN_BID
)
from utils import log, timed


def _calculate_dte(expiry_str: str) -> int:
    """Calculate days to expiration from an expiry date string."""
    try:
        expiry = datetime.strptime(expiry_str, "%Y-%m-%d")
        return (expiry - datetime.now()).days
    except Exception:
        return 0


def scan_options_for_stock(
    ticker: str,
    spot_price: float,
    delta_min: float,
    delta_max: float,
) -> list[dict]:
    """
    Scan put options chain for a single stock.
    Returns qualifying contracts sorted by annualized ROC.
    """
    try:
        stock = yf.Ticker(ticker)
        expirations = stock.options

        if not expirations:
            return []

        qualifying = []

        for exp_date in expirations:
            dte = _calculate_dte(exp_date)

            # Filter to 30-45 DTE window
            if dte < MIN_DTE or dte > MAX_DTE:
                continue

            try:
                chain = stock.option_chain(exp_date)
                puts = chain.puts
            except Exception:
                continue

            if puts.empty:
                continue

            for _, row in puts.iterrows():
                strike = row.get("strike", 0)
                bid = row.get("bid", 0)
                ask = row.get("ask", 0)
                oi = row.get("openInterest", 0)
                iv = row.get("impliedVolatility", 0)
                contract = row.get("contractSymbol", "")

                # Basic liquidity filters
                if bid < MIN_BID:
                    continue
                if oi is not None and oi < MIN_OPEN_INTEREST:
                    continue

                mid_price = (bid + ask) / 2 if ask > 0 else bid

                # Buffer calculation: how far OTM the strike is
                buffer_pct = ((spot_price - strike) / spot_price) * 100

                if buffer_pct < MIN_BUFFER_PCT:
                    continue

                # Approximate delta from IV using simplified Black-Scholes
                approx_delta = _approximate_delta(spot_price, strike, dte, iv)

                if approx_delta is None:
                    continue

                abs_delta = abs(approx_delta)
                if abs_delta < delta_min or abs_delta > delta_max:
                    continue

                # ROC calculation (annualized)
                collateral = strike * 100  # Per contract
                premium = mid_price * 100
                raw_roc = (premium / collateral) * 100 if collateral > 0 else 0
                annualized_roc = (raw_roc / dte * 365) if dte > 0 else 0

                if annualized_roc < MIN_ANNUALIZED_ROC:
                    continue

                break_even = strike - mid_price

                qualifying.append({
                    "ticker": ticker,
                    "contract": contract,
                    "expiration": exp_date,
                    "dte": dte,
                    "strike": strike,
                    "bid": round(bid, 2),
                    "ask": round(ask, 2),
                    "mid_price": round(mid_price, 2),
                    "delta": round(abs_delta, 3),
                    "iv": round(iv * 100, 1) if iv else 0,
                    "open_interest": int(oi) if oi else 0,
                    "buffer_pct": round(buffer_pct, 1),
                    "raw_roc_pct": round(raw_roc, 2),
                    "annualized_roc_pct": round(annualized_roc, 1),
                    "break_even": round(break_even, 2),
                    "collateral_per_contract": round(collateral, 0),
                    "premium_per_contract": round(premium, 0),
                    "spot_price": round(spot_price, 2),
                })

        # Sort by annualized ROC (best first), return top 3
        qualifying.sort(key=lambda x: x["annualized_roc_pct"], reverse=True)
        return qualifying[:3]

    except Exception as e:
        log.warning(f"⚠️  Options scan failed for {ticker}: {e}")
        return []


def _approximate_delta(spot, strike, dte, iv) -> float | None:
    """
    Approximate put delta using simplified Black-Scholes.
    Returns negative delta (put convention) or None if inputs are invalid.
    """
    if not all([spot > 0, strike > 0, dte > 0, iv and iv > 0]):
        return None

    try:
        from scipy.stats import norm
        t = dte / 365.0
        r = 0.045  # Risk-free rate approximation
        sigma = iv  # IV is already in decimal from yfinance

        d1 = (np.log(spot / strike) + (r + 0.5 * sigma**2) * t) / (sigma * np.sqrt(t))
        delta = norm.cdf(d1) - 1  # Put delta is N(d1) - 1

        return delta
    except Exception:
        # Rough approximation fallback
        moneyness = (spot - strike) / spot
        if moneyness > 0.15:
            return -0.10
        elif moneyness > 0.10:
            return -0.20
        elif moneyness > 0.05:
            return -0.30
        else:
            return -0.40


@timed
def scan_all_options(
    candidates: list[dict],
    delta_min: float,
    delta_max: float,
) -> list[dict]:
    """
    Scan options for all candidate stocks.
    Returns list of stocks with their qualifying put contracts.
    """
    log.info(f"🔎 Scanning options for {len(candidates)} candidates...")

    results = []

    for stock in candidates:
        ticker = stock["ticker"]
        price = stock["price"]

        puts = scan_options_for_stock(ticker, price, delta_min, delta_max)

        if puts:
            results.append({
                **stock,
                "qualifying_puts": puts,
                "best_put": puts[0],
            })
            log.info(
                f"  ✅ {ticker}: {len(puts)} puts found | "
                f"Best: {puts[0]['strike']}P @ ${puts[0]['mid_price']} | "
                f"Δ={puts[0]['delta']} | Buffer={puts[0]['buffer_pct']}% | "
                f"ROC={puts[0]['annualized_roc_pct']}%"
            )
        else:
            log.info(f"  ❌ {ticker}: No qualifying puts")

    log.info(f"🎯 {len(results)} stocks with qualifying put opportunities")
    return results
