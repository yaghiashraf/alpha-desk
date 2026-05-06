"""
AlphaDesk Configuration
All thresholds, API keys, and stock universe settings.
"""
import os

# ─── API Keys ─────────────────────────────────────────────
ALPACA_API_KEY = os.environ.get("ALPACA_API_KEY", "")
ALPACA_API_SECRET = os.environ.get("ALPACA_API_SECRET", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
FRED_API_KEY = os.environ.get("FRED_API_KEY", "")
TWELVE_DATA_API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "")

# ─── Groq Model ───────────────────────────────────────────
GROQ_MODEL = "llama-3.3-70b-versatile"

# ─── Stock Universe ───────────────────────────────────────
MIN_MARKET_CAP = 2_000_000_000       # $2B minimum
MIN_AVG_VOLUME = 500_000             # 500K avg daily volume
EXCLUDE_SECTORS = []                  # e.g. ["Healthcare"] to skip biotech
EARNINGS_BLACKOUT_DAYS = 7            # Skip stocks with earnings within N days

# ─── Valuation Scoring ───────────────────────────────────
VALUATION_PASS_THRESHOLD = 60         # AlphaScore ≥ 60 passes to options scan
VALUATION_WEIGHTS = {
    "analyst_consensus": 0.20,
    "pe_valuation": 0.15,
    "growth_value": 0.15,
    "balance_sheet": 0.15,
    "profitability": 0.10,
    "technical": 0.10,
    "macro_alignment": 0.10,
    "insider_short": 0.05,
}

# ─── VIX Regime Thresholds ────────────────────────────────
VIX_LOW_THRESHOLD = 15
VIX_HIGH_THRESHOLD = 25

# Delta targeting by regime
DELTA_RANGES = {
    "LOW":    (0.25, 0.35),   # VIX < 15: aggressive
    "MEDIUM": (0.20, 0.30),   # 15 ≤ VIX < 25: balanced
    "HIGH":   (0.15, 0.20),   # VIX ≥ 25: defensive
}

# ─── Options Criteria ─────────────────────────────────────
MIN_DTE = 30
MAX_DTE = 45
MIN_BUFFER_PCT = 7.0                  # Minimum % below spot price
MIN_ANNUALIZED_ROC = 3.0              # Minimum annualized return on capital
MIN_OPEN_INTEREST = 10                # Minimum open interest for liquidity
MIN_BID = 0.10                        # Minimum bid price (avoid pennies)

# ─── Output ───────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
HISTORY_DIR = os.path.join(DATA_DIR, "history")

# ─── S&P 500 Tickers (subset for fast scans, full list loaded dynamically) ───
# Will be fetched from Wikipedia in scanner.py
SP500_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
