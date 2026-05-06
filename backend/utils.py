"""
AlphaDesk Utilities
Shared helpers for logging, timing, and data formatting.
"""
import json
import os
import time
import logging
from datetime import datetime, timezone

# ─── Logging Setup ────────────────────────────────────────
def setup_logger(name: str = "alphadesk") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        fmt = logging.Formatter(
            "%(asctime)s │ %(levelname)-7s │ %(message)s",
            datefmt="%H:%M:%S"
        )
        handler.setFormatter(fmt)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

log = setup_logger()

# ─── Timing Decorator ─────────────────────────────────────
def timed(func):
    """Decorator to log function execution time."""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        log.info(f"⏱  {func.__name__} completed in {elapsed:.1f}s")
        return result
    return wrapper

# ─── JSON Helpers ──────────────────────────────────────────
def save_json(data: dict, filepath: str):
    """Save dict as pretty-printed JSON."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2, default=str)
    log.info(f"💾 Saved {filepath}")

def load_json(filepath: str) -> dict:
    """Load JSON from file."""
    with open(filepath, "r") as f:
        return json.load(f)

# ─── Timestamp Helpers ─────────────────────────────────────
def now_est() -> str:
    """Current time in EST as a formatted string."""
    from dateutil import tz
    est = tz.gettz("America/New_York")
    return datetime.now(est).strftime("%Y-%m-%d %I:%M %p EST")

def scan_label() -> str:
    """Label for the current scan (e.g., '2026-05-06_10am')."""
    from dateutil import tz
    est = tz.gettz("America/New_York")
    now = datetime.now(est)
    period = "10am" if now.hour < 12 else "2pm"
    return f"{now.strftime('%Y-%m-%d')}_{period}"

# ─── Number Formatting ────────────────────────────────────
def fmt_pct(value: float, decimals: int = 1) -> str:
    """Format a decimal as percentage string."""
    if value is None:
        return "N/A"
    return f"{value:.{decimals}f}%"

def fmt_dollars(value: float) -> str:
    """Format as dollar amount."""
    if value is None:
        return "N/A"
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.1f}B"
    if value >= 1_000_000:
        return f"${value / 1_000_000:.1f}M"
    return f"${value:,.2f}"

def safe_get(info: dict, key: str, default=None):
    """Safely get a value from a dict, returning default if missing or None."""
    val = info.get(key)
    return val if val is not None else default
