"""
AlphaDesk Volatility Regime Classifier
Determines current VIX regime and sets delta targeting.
"""
import yfinance as yf
from config import VIX_LOW_THRESHOLD, VIX_HIGH_THRESHOLD, DELTA_RANGES
from utils import log, timed


@timed
def classify_vix_regime() -> dict:
    """Fetch current VIX level and classify the volatility regime."""
    try:
        vix = yf.Ticker("^VIX")
        hist = vix.history(period="5d")
        if hist.empty:
            log.warning("⚠️  Could not fetch VIX data, defaulting to MEDIUM")
            return _default_regime()

        current_vix = float(hist["Close"].iloc[-1])
        prev_vix = float(hist["Close"].iloc[-2]) if len(hist) > 1 else current_vix

        if current_vix < VIX_LOW_THRESHOLD:
            regime = "LOW"
        elif current_vix >= VIX_HIGH_THRESHOLD:
            regime = "HIGH"
        else:
            regime = "MEDIUM"

        delta_min, delta_max = DELTA_RANGES[regime]
        vix_5d = hist["Close"].tolist()
        trend = "rising" if vix_5d[-1] > vix_5d[0] else "falling"

        result = {
            "vix_current": round(current_vix, 2),
            "vix_prev_close": round(prev_vix, 2),
            "vix_change": round(current_vix - prev_vix, 2),
            "vix_regime": regime,
            "vix_trend": trend,
            "delta_min": delta_min,
            "delta_max": delta_max,
            "delta_target": round((delta_min + delta_max) / 2, 2),
            "vix_5d_history": [round(v, 2) for v in vix_5d],
            "description": _regime_desc(regime, current_vix),
        }
        log.info(f"📈 VIX: {current_vix:.1f} | Regime: {regime} | Delta: {delta_min}-{delta_max}")
        return result
    except Exception as e:
        log.error(f"❌ VIX classification failed: {e}")
        return _default_regime()


def _default_regime() -> dict:
    return {
        "vix_current": 20.0, "vix_prev_close": 20.0, "vix_change": 0,
        "vix_regime": "MEDIUM", "vix_trend": "stable",
        "delta_min": 0.20, "delta_max": 0.30, "delta_target": 0.25,
        "vix_5d_history": [20.0],
        "description": "Medium volatility (default). Balanced delta targeting.",
    }


def _regime_desc(regime: str, vix: float) -> str:
    descs = {
        "LOW": f"Low vol (VIX {vix:.1f}). Thin premiums → higher delta 0.25-0.35.",
        "MEDIUM": f"Medium vol (VIX {vix:.1f}). Balanced delta 0.20-0.30.",
        "HIGH": f"High vol (VIX {vix:.1f}). Rich premiums → lower delta 0.15-0.20, wider buffer.",
    }
    return descs.get(regime, descs["MEDIUM"])
