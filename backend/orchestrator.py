"""
AlphaDesk Orchestrator
Main pipeline: scan → score → options → agents → output.
This is the entry point for GitHub Actions.
"""
import os
import sys
import json
from datetime import datetime

# Add backend dir to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from config import DATA_DIR, HISTORY_DIR
from utils import log, timed, save_json, scan_label, now_est
from scanner import scan_universe, fetch_sp500_tickers
from valuation import score_stocks, get_candidates
from volatility import classify_vix_regime
from macro import fetch_macro_context
from options_scanner import scan_all_options
from agents import run_analyst_session


@timed
def run_pipeline():
    """Execute the full AlphaDesk scanning pipeline."""

    log.info("═" * 60)
    log.info("🏢 AlphaDesk Pipeline Starting")
    log.info(f"📅 {now_est()}")
    log.info("═" * 60)

    # ── Step 1: VIX Regime ──
    log.info("\n📊 Step 1: Classifying volatility regime...")
    vol_regime = classify_vix_regime()

    # ── Step 2: Macro Context ──
    log.info("\n🏛️  Step 2: Fetching macro indicators...")
    macro_context = fetch_macro_context()

    # ── Step 3: Scan Universe ──
    log.info("\n🔍 Step 3: Scanning stock universe...")
    tickers = fetch_sp500_tickers()
    stocks = scan_universe(tickers, max_workers=8)

    if not stocks:
        log.error("❌ No stocks returned from scanner. Aborting.")
        return

    # ── Step 4: Score Valuations ──
    log.info("\n📊 Step 4: Scoring valuations...")
    scored = score_stocks(stocks, macro_context)
    candidates = get_candidates(scored)

    if not candidates:
        log.warning("⚠️  No stocks passed valuation threshold. Saving empty results.")
        _save_results([], {"discussions": [], "final_picks": []}, vol_regime, macro_context, scored)
        return

    # ── Step 5: Options Scan ──
    log.info("\n🔎 Step 5: Scanning options chains...")
    stocks_with_puts = scan_all_options(
        candidates,
        delta_min=vol_regime["delta_min"],
        delta_max=vol_regime["delta_max"],
    )

    if not stocks_with_puts:
        log.warning("⚠️  No qualifying put opportunities found.")
        _save_results([], {"discussions": [], "final_picks": []}, vol_regime, macro_context, scored)
        return

    # ── Step 6: Analyst Session ──
    log.info("\n💬 Step 6: Running analyst team session...")
    session = run_analyst_session(stocks_with_puts, macro_context, vol_regime)

    # ── Step 7: Save Results ──
    log.info("\n💾 Step 7: Saving results...")
    _save_results(stocks_with_puts, session, vol_regime, macro_context, scored)

    log.info("\n" + "═" * 60)
    log.info(f"✅ Pipeline complete! {len(session.get('final_picks', []))} picks generated.")
    log.info("═" * 60)


def _save_results(
    stocks_with_puts: list,
    session: dict,
    vol_regime: dict,
    macro_context: dict,
    all_scored: list,
):
    """Save scan results to JSON files."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(HISTORY_DIR, exist_ok=True)

    label = scan_label()
    timestamp = now_est()

    # ── Latest Scan (overwritten each run) ──
    latest = {
        "scan_timestamp": timestamp,
        "scan_label": label,
        "volatility": vol_regime,
        "macro": macro_context,
        "total_stocks_scanned": len(all_scored),
        "candidates_count": len(stocks_with_puts),
        "picks": session.get("final_picks", []),
        "all_opportunities": [
            {
                "ticker": s["ticker"],
                "name": s["name"],
                "sector": s["sector"],
                "price": s["price"],
                "alpha_score": s["alpha_score"],
                "upside_pct": s.get("upside_pct", 0),
                "score_breakdown": s.get("score_breakdown", {}),
                "best_put": s.get("best_put", {}),
                "qualifying_puts": s.get("qualifying_puts", []),
            }
            for s in stocks_with_puts
        ],
        "top_scored": [
            {
                "ticker": s["ticker"],
                "name": s.get("name", ""),
                "sector": s.get("sector", ""),
                "alpha_score": s["alpha_score"],
                "price": s.get("price"),
                "upside_pct": s.get("upside_pct", 0),
            }
            for s in all_scored[:30]
        ],
    }
    save_json(latest, os.path.join(DATA_DIR, "latest_scan.json"))

    # ── Analyst Discussion (overwritten each run) ──
    save_json(session, os.path.join(DATA_DIR, "analyst_discussion.json"))

    # ── Historical Archive ──
    save_json(latest, os.path.join(HISTORY_DIR, f"{label}.json"))
    save_json(session, os.path.join(HISTORY_DIR, f"{label}_discussion.json"))


if __name__ == "__main__":
    run_pipeline()
