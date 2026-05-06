import { ScanData, AnalystSession } from "./types";

const REPO_OWNER = "yaghiashraf";
const REPO_NAME = "alpha-desk";
const BRANCH = "master";

function rawUrl(path: string): string {
  return `https://raw.githubusercontent.com/${REPO_OWNER}/${REPO_NAME}/${BRANCH}/${path}`;
}

export async function fetchScanData(): Promise<ScanData | null> {
  try {
    const res = await fetch(rawUrl("data/latest_scan.json"), {
      next: { revalidate: 300 }, // 5-minute ISR
    });
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

export async function fetchDiscussion(): Promise<AnalystSession | null> {
  try {
    const res = await fetch(rawUrl("data/analyst_discussion.json"), {
      next: { revalidate: 300 },
    });
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

// Demo data for initial deployment before first scan
export function getDemoScanData(): ScanData {
  return {
    scan_timestamp: "2026-05-06 10:00 AM EST",
    scan_label: "2026-05-06_10am",
    volatility: {
      vix_current: 18.5,
      vix_prev_close: 19.2,
      vix_change: -0.7,
      vix_regime: "MEDIUM",
      vix_trend: "falling",
      delta_min: 0.20,
      delta_max: 0.30,
      delta_target: 0.25,
      vix_5d_history: [21.3, 20.1, 19.8, 19.2, 18.5],
      description: "Medium vol (VIX 18.5). Balanced delta 0.20-0.30.",
    },
    macro: {
      fed_funds_rate: 4.25,
      treasury_10y: 4.15,
      treasury_2y: 3.85,
      yield_spread_10y2y: 0.30,
      unemployment_rate: 4.1,
      rate_trend: "moderate",
      yield_curve_inverted: false,
      summary: "Fed Funds at 4.25%. Yield curve positive (0.30%). Rate environment is moderate.",
    },
    total_stocks_scanned: 503,
    candidates_count: 8,
    picks: [
      { ticker: "AAPL", decision: "STRONG PASS", confidence: 9, alpha_score: 78.5, best_put: { ticker: "AAPL", contract: "AAPL260619P00195000", expiration: "2026-06-19", dte: 44, strike: 195, bid: 2.65, ask: 2.85, mid_price: 2.75, delta: 0.22, iv: 24.5, open_interest: 1250, buffer_pct: 8.7, raw_roc_pct: 1.41, annualized_roc_pct: 11.7, break_even: 192.25, collateral_per_contract: 19500, premium_per_contract: 275, spot_price: 213.5 } },
      { ticker: "MSFT", decision: "PASS", confidence: 7, alpha_score: 75.2, best_put: { ticker: "MSFT", contract: "MSFT260619P00400000", expiration: "2026-06-19", dte: 44, strike: 400, bid: 5.10, ask: 5.40, mid_price: 5.25, delta: 0.24, iv: 22.8, open_interest: 890, buffer_pct: 9.1, raw_roc_pct: 1.31, annualized_roc_pct: 10.9, break_even: 394.75, collateral_per_contract: 40000, premium_per_contract: 525, spot_price: 440 } },
      { ticker: "GOOGL", decision: "PASS", confidence: 7, alpha_score: 73.8, best_put: { ticker: "GOOGL", contract: "GOOGL260619P00165000", expiration: "2026-06-19", dte: 44, strike: 165, bid: 2.10, ask: 2.30, mid_price: 2.20, delta: 0.21, iv: 26.1, open_interest: 720, buffer_pct: 8.3, raw_roc_pct: 1.33, annualized_roc_pct: 11.1, break_even: 162.80, collateral_per_contract: 16500, premium_per_contract: 220, spot_price: 180 } },
      { ticker: "JPM", decision: "PASS", confidence: 8, alpha_score: 72.1, best_put: { ticker: "JPM", contract: "JPM260619P00215000", expiration: "2026-06-19", dte: 44, strike: 215, bid: 3.00, ask: 3.30, mid_price: 3.15, delta: 0.23, iv: 28.3, open_interest: 450, buffer_pct: 7.8, raw_roc_pct: 1.47, annualized_roc_pct: 12.2, break_even: 211.85, collateral_per_contract: 21500, premium_per_contract: 315, spot_price: 233.2 } },
    ],
    all_opportunities: [],
    top_scored: [
      { ticker: "AAPL", name: "Apple Inc.", sector: "Technology", alpha_score: 78.5, price: 213.5, upside_pct: 14.2 },
      { ticker: "MSFT", name: "Microsoft Corp", sector: "Technology", alpha_score: 75.2, price: 440, upside_pct: 11.8 },
      { ticker: "GOOGL", name: "Alphabet Inc.", sector: "Communication Services", alpha_score: 73.8, price: 180, upside_pct: 16.5 },
      { ticker: "JPM", name: "JPMorgan Chase", sector: "Financials", alpha_score: 72.1, price: 233.2, upside_pct: 8.9 },
      { ticker: "UNH", name: "UnitedHealth Group", sector: "Healthcare", alpha_score: 71.5, price: 520, upside_pct: 12.3 },
      { ticker: "V", name: "Visa Inc.", sector: "Financials", alpha_score: 70.8, price: 310, upside_pct: 9.5 },
      { ticker: "HD", name: "Home Depot", sector: "Consumer Cyclical", alpha_score: 69.2, price: 380, upside_pct: 10.1 },
      { ticker: "PG", name: "Procter & Gamble", sector: "Consumer Defensive", alpha_score: 68.5, price: 168, upside_pct: 7.8 },
    ],
  };
}

export function getDemoDiscussion(): AnalystSession {
  return {
    timestamp: "2026-05-06 10:00 AM EST",
    vix_regime: "MEDIUM",
    vix_current: 18.5,
    macro_summary: "Fed Funds at 4.25%. Yield curve positive. Rate environment is moderate.",
    stocks_discussed: 4,
    discussions: [
      {
        ticker: "AAPL",
        decision: "STRONG PASS",
        confidence: 9,
        num_rounds: 4,
        transcript: [
          { agent: "moderator", name: "Floor Manager", emoji: "🟣", color: "#ce93d8", message: "Alright desk, market's open. VIX sitting at 18.5, medium vol regime. We've got 8 candidates that passed screening. First up — AAPL, AlphaScore 78.5. Let's hear it.", round: 1 },
          { agent: "marcus", name: "Marcus Chen", emoji: "🟢", color: "#00e676", role: "Chief Strategist", message: "AAPL's sitting at a sweet spot. Tech's in a secular uptrend, and we've got 14% analyst upside to target. With VIX at 18, the Jun 195P gives us solid premium without overreaching. Macro backdrop is favorable — rates stabilizing benefits mega-cap tech.", round: 2 },
          { agent: "sarah", name: "Sarah Williams", emoji: "🔵", color: "#448aff", role: "Fundamental Analyst", message: "Forward PE at 24x is below the 5-year average of 27x. Free cash flow machine — $110B annually. Balance sheet is pristine, D/E under 200%. This is exactly the kind of stock you WANT to be assigned on. 20 analysts covering with a strong buy consensus.", round: 2 },
          { agent: "raj", name: "Raj Patel", emoji: "🟡", color: "#ffd740", role: "Quant & Risk", message: "The numbers check out. Jun 195P at $2.75, delta 0.22. Buffer is 8.7% — comfortably above our 7% minimum. Annualized ROC of 11.7% is excellent. Break-even at $192.25, which hasn't been touched since March. Probability of profit roughly 78%.", round: 2 },
          { agent: "elena", name: "Elena Rodriguez", emoji: "🔴", color: "#ff5252", role: "Technical Analyst", message: "Chart looks constructive. Price above both 50 and 200 SMA, golden cross intact. The $195 strike sits right at the 200-day moving average — a natural support level. RSI at 52, not overbought. Volume pattern is healthy.", round: 2 },
          { agent: "david", name: "David Kim", emoji: "⚪", color: "#b0bec5", role: "Devil's Advocate", message: "One flag — WWDC is June 9th, ten days before expiry. Any AI hardware disappointment could gap this down 5-8%. Are we comfortable with that event risk? Also, trade tensions with China could flare up.", round: 3 },
          { agent: "marcus", name: "Marcus Chen", emoji: "🟢", color: "#00e676", role: "Chief Strategist", message: "Fair point on WWDC, but AAPL typically rallies into and through developer events. Even a worst-case 8% drop from here puts us at $196 — still above our strike. The buffer accounts for it.", round: 3 },
          { agent: "raj", name: "Raj Patel", emoji: "🟡", color: "#ffd740", role: "Quant & Risk", message: "IV is pricing in the event already at 24.5%. Even if we stress-test a 2-sigma move, the 195 strike holds. Max loss on assignment is buying AAPL at an effective cost basis of $192.25 — a 10% discount to today. That's a portfolio anchor, not a risk.", round: 3 },
          { agent: "moderator", name: "Floor Manager", emoji: "🟣", color: "#ce93d8", message: "Calling the vote. I'm seeing strong conviction across the desk. STRONG PASS on AAPL Jun 195P. Confidence 9/10. Flag noted on WWDC proximity.", round: 4 },
        ],
      },
      {
        ticker: "MSFT",
        decision: "PASS",
        confidence: 7,
        num_rounds: 4,
        transcript: [
          { agent: "moderator", name: "Floor Manager", emoji: "🟣", color: "#ce93d8", message: "Next up — MSFT at $440, AlphaScore 75.2. Cloud and AI growth story continues. Desk, what do we think?", round: 1 },
          { agent: "sarah", name: "Sarah Williams", emoji: "🔵", color: "#448aff", role: "Fundamental Analyst", message: "Azure growth reaccelerating to 32% YoY. Forward PE at 30x is reasonable for a 15% EPS grower. Analyst consensus is strong buy with $490 target — 11.8% upside. Fortress balance sheet.", round: 2 },
          { agent: "elena", name: "Elena Rodriguez", emoji: "🔴", color: "#ff5252", role: "Technical Analyst", message: "Consolidating in a bull flag between $430-$450. The $400 strike is well below the 200 SMA at $415. Strong support zone from October breakout. I like the setup.", round: 2 },
          { agent: "raj", name: "Raj Patel", emoji: "🟡", color: "#ffd740", role: "Quant & Risk", message: "400P Jun at $5.25. Delta 0.24, buffer 9.1%, annualized ROC 10.9%. Higher collateral at $40K per contract though. Good risk/reward ratio.", round: 2 },
          { agent: "david", name: "David Kim", emoji: "⚪", color: "#b0bec5", role: "Devil's Advocate", message: "Antitrust overhang from the EU cloud investigation. Also, $40K collateral per contract ties up a lot of capital. Are there better uses of that margin?", round: 3 },
          { agent: "marcus", name: "Marcus Chen", emoji: "🟢", color: "#00e676", role: "Chief Strategist", message: "EU risk is priced in and has been for months. The capital intensity is a valid concern — this is more of a larger portfolio position. For the right account size, it's a clean trade.", round: 3 },
          { agent: "moderator", name: "Floor Manager", emoji: "🟣", color: "#ce93d8", message: "PASS on MSFT Jun 400P. Confidence 7/10. Solid fundamentals but note the higher capital requirement.", round: 4 },
        ],
      },
    ],
    final_picks: [
      { ticker: "AAPL", decision: "STRONG PASS", confidence: 9, alpha_score: 78.5, best_put: {} as any },
      { ticker: "MSFT", decision: "PASS", confidence: 7, alpha_score: 75.2, best_put: {} as any },
    ],
  };
}
