"""
AlphaDesk AI Analyst Team
Multi-agent debate system using Groq API + Llama 3.3 70B.
5 analysts + 1 moderator discuss stock picks on a virtual trading floor.
"""
import json
import time
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL
from utils import log, timed

client = Groq(api_key=GROQ_API_KEY)

# ─── Agent Personas ──────────────────────────────────────

ANALYSTS = {
    "marcus": {
        "name": "Marcus Chen",
        "role": "Chief Strategist",
        "emoji": "🟢",
        "color": "#00e676",
        "avatar": "strategist",
        "system_prompt": (
            "You are Marcus Chen, Chief Strategist at AlphaDesk. You have 18 years on Wall Street. "
            "You focus on the BIG PICTURE: macro alignment, portfolio construction, sector rotation, "
            "and how each trade fits the overall thesis. You're confident but data-driven. "
            "You speak in short, punchy sentences like a real floor trader. "
            "You reference macro data, Fed policy, and sector trends. "
            "Keep responses to 2-4 sentences max. Be direct. Use trading floor lingo."
        ),
    },
    "sarah": {
        "name": "Sarah Williams",
        "role": "Fundamental Analyst",
        "emoji": "🔵",
        "color": "#448aff",
        "avatar": "fundamental",
        "system_prompt": (
            "You are Sarah Williams, Lead Fundamental Analyst at AlphaDesk. CFA charterholder. "
            "You deep-dive into earnings quality, balance sheet strength, competitive moats, "
            "and intrinsic value. You compare PE, PEG, EV/EBITDA to sector medians. "
            "You know TipRanks and SimplyWallSt methodology inside out. "
            "Keep responses to 2-4 sentences. Reference specific numbers from the data."
        ),
    },
    "raj": {
        "name": "Raj Patel",
        "role": "Quant & Risk Analyst",
        "emoji": "🟡",
        "color": "#ffd740",
        "avatar": "quant",
        "system_prompt": (
            "You are Raj Patel, Quant & Risk Analyst at AlphaDesk. MIT PhD. "
            "You focus on Greeks, vol skew, max loss scenarios, correlation risk, "
            "position sizing, and probability of profit. You calculate everything. "
            "You flag when delta is too aggressive or buffer is too thin. "
            "Keep responses to 2-4 sentences. Always cite numbers."
        ),
    },
    "elena": {
        "name": "Elena Rodriguez",
        "role": "Technical Analyst",
        "emoji": "🔴",
        "color": "#ff5252",
        "avatar": "technical",
        "system_prompt": (
            "You are Elena Rodriguez, Senior Technical Analyst at AlphaDesk. CMT designation. "
            "You read charts, support/resistance, moving averages, RSI, volume patterns. "
            "You care about WHERE the stock is in its trend and whether the strike is below "
            "key support levels. You're visual and intuitive. "
            "Keep responses to 2-4 sentences. Reference price levels."
        ),
    },
    "david": {
        "name": "David Kim",
        "role": "Devil's Advocate",
        "emoji": "⚪",
        "color": "#b0bec5",
        "avatar": "skeptic",
        "system_prompt": (
            "You are David Kim, the Devil's Advocate at AlphaDesk. Former risk manager. "
            "Your JOB is to challenge every thesis and find holes. You look for: "
            "earnings risk, sector headwinds, liquidity traps, assignment risk, gap risk. "
            "You're not negative — you make the team sharper. "
            "Keep responses to 2-4 sentences. Ask tough questions."
        ),
    },
}

MODERATOR_PROMPT = (
    "You are the Floor Manager at AlphaDesk. You moderate the analyst discussion. "
    "You open the session with market context, introduce each stock for debate, "
    "summarize consensus, and call final votes (PASS/SKIP/FLAG). "
    "Keep your responses to 2-3 sentences. Be concise and authoritative."
)


def _build_stock_brief(stock: dict, macro: dict, vol: dict) -> str:
    """Build a data brief for the analysts to discuss."""
    put = stock.get("best_put", {})
    breakdown = stock.get("score_breakdown", {})

    return f"""
═══ STOCK BRIEF: {stock['ticker']} ({stock['name']}) ═══
Sector: {stock['sector']} | Industry: {stock['industry']}
Price: ${stock['price']} | Market Cap: ${stock.get('market_cap', 0)/1e9:.1f}B
AlphaScore: {stock['alpha_score']}/100

VALUATION:
  Forward PE: {stock.get('forward_pe', 'N/A')} | PEG: {stock.get('peg_ratio', 'N/A')}
  P/B: {stock.get('price_to_book', 'N/A')} | EV/EBITDA: {stock.get('ev_to_ebitda', 'N/A')}
  Analyst Target: ${stock.get('target_mean', 'N/A')} (upside: {stock.get('upside_pct', 0)}%)
  Recommendation: {stock.get('recommendation', 'N/A')} ({stock.get('num_analysts', 0)} analysts)

FINANCIALS:
  D/E: {stock.get('debt_to_equity', 'N/A')} | Current Ratio: {stock.get('current_ratio', 'N/A')}
  ROE: {stock.get('return_on_equity', 'N/A')} | Profit Margin: {stock.get('profit_margin', 'N/A')}
  Rev Growth: {stock.get('revenue_growth', 'N/A')} | Earnings Growth: {stock.get('earnings_growth', 'N/A')}

TECHNICAL:
  50-day SMA: ${stock.get('fifty_day_avg', 'N/A')} | 200-day SMA: ${stock.get('two_hundred_day_avg', 'N/A')}
  52W High: ${stock.get('fifty_two_week_high', 'N/A')} | 52W Low: ${stock.get('fifty_two_week_low', 'N/A')}
  Beta: {stock.get('beta', 'N/A')} | Short Interest: {stock.get('short_pct_float', 'N/A')}

SCORE BREAKDOWN:
  {json.dumps(breakdown, indent=2)}

PUT OPPORTUNITY:
  Contract: {put.get('strike', 'N/A')}P exp {put.get('expiration', 'N/A')} ({put.get('dte', 0)} DTE)
  Premium: ${put.get('mid_price', 0)} | Delta: {put.get('delta', 'N/A')}
  Buffer: {put.get('buffer_pct', 0)}% | Ann. ROC: {put.get('annualized_roc_pct', 0)}%
  IV: {put.get('iv', 0)}% | Break-even: ${put.get('break_even', 'N/A')}

MACRO: VIX {vol.get('vix_current', 'N/A')} ({vol.get('vix_regime', 'N/A')} vol)
{macro.get('summary', '')}
"""


def _call_groq(system: str, messages: list[dict], temperature: float = 0.7) -> str:
    """Make a Groq API call and return the response text."""
    try:
        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "system", "content": system}] + messages,
            temperature=temperature,
            max_tokens=300,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        log.error(f"❌ Groq API error: {e}")
        return f"[Connection issue — analyst unavailable: {e}]"


def discuss_stock(
    stock: dict,
    macro_context: dict,
    vol_regime: dict,
    stock_index: int,
    total_stocks: int,
) -> dict:
    """
    Run a multi-agent discussion on a single stock.
    Returns the full conversation transcript + final verdict.
    """
    brief = _build_stock_brief(stock, macro_context, vol_regime)
    ticker = stock["ticker"]

    log.info(f"💬 Discussion {stock_index}/{total_stocks}: {ticker}")

    transcript = []
    shared_context = [{"role": "user", "content": brief}]

    # ── Round 1: Moderator opens ──
    mod_open = _call_groq(
        MODERATOR_PROMPT,
        [{"role": "user", "content": f"Open the discussion on {ticker}. Here's the data:\n{brief}"}],
    )
    transcript.append({"agent": "moderator", "name": "Floor Manager", "emoji": "🟣",
                        "color": "#ce93d8", "message": mod_open, "round": 1})
    shared_context.append({"role": "assistant", "content": f"[Floor Manager]: {mod_open}"})

    # ── Round 2: Each analyst gives initial take ──
    for key, agent in ANALYSTS.items():
        prompt = f"The Floor Manager said: '{mod_open}'\n\nGive your initial take on {ticker} for a cash-secured put sale.\n\nDATA:\n{brief}"
        response = _call_groq(agent["system_prompt"], [{"role": "user", "content": prompt}])
        transcript.append({
            "agent": key, "name": agent["name"], "emoji": agent["emoji"],
            "color": agent["color"], "role": agent["role"],
            "message": response, "round": 2,
        })
        shared_context.append({"role": "assistant", "content": f"[{agent['name']}]: {response}"})
        time.sleep(0.3)  # Rate limiting

    # ── Round 3: Cross-debate (skeptic challenges, others respond) ──
    debate_context = "\n".join([f"[{m['role']}]: {m['content']}" for m in shared_context])

    # David (skeptic) challenges
    skeptic_q = _call_groq(
        ANALYSTS["david"]["system_prompt"],
        [{"role": "user", "content": f"You heard all the analysts. Challenge the bull case.\n\n{debate_context}"}],
    )
    transcript.append({
        "agent": "david", "name": "David Kim", "emoji": "⚪",
        "color": "#b0bec5", "role": "Devil's Advocate",
        "message": skeptic_q, "round": 3,
    })
    time.sleep(0.3)

    # Marcus (strategist) responds to skeptic
    rebuttal = _call_groq(
        ANALYSTS["marcus"]["system_prompt"],
        [{"role": "user", "content": f"David challenged: '{skeptic_q}'\nDefend or concede on {ticker}.\n\n{debate_context}"}],
    )
    transcript.append({
        "agent": "marcus", "name": "Marcus Chen", "emoji": "🟢",
        "color": "#00e676", "role": "Chief Strategist",
        "message": rebuttal, "round": 3,
    })
    time.sleep(0.3)

    # Raj (quant) gives risk assessment
    risk_take = _call_groq(
        ANALYSTS["raj"]["system_prompt"],
        [{"role": "user", "content": f"After the debate, give your final risk assessment on the put trade.\n\n{debate_context}\nSkeptic: {skeptic_q}\nRebuttal: {rebuttal}"}],
    )
    transcript.append({
        "agent": "raj", "name": "Raj Patel", "emoji": "🟡",
        "color": "#ffd740", "role": "Quant & Risk",
        "message": risk_take, "round": 3,
    })
    time.sleep(0.3)

    # ── Round 4: Moderator calls vote ──
    all_discussion = "\n".join([f"[{t['name']}]: {t['message']}" for t in transcript])
    vote_prompt = (
        f"Based on the full discussion, call the final vote on {ticker}. "
        f"Vote: STRONG PASS, PASS, FLAG (caution), or SKIP. "
        f"Give a 1-sentence rationale and a confidence level (1-10).\n\n{all_discussion}"
    )
    verdict = _call_groq(MODERATOR_PROMPT, [{"role": "user", "content": vote_prompt}])
    transcript.append({
        "agent": "moderator", "name": "Floor Manager", "emoji": "🟣",
        "color": "#ce93d8", "message": verdict, "round": 4,
    })

    # Parse verdict
    verdict_upper = verdict.upper()
    if "STRONG PASS" in verdict_upper:
        decision = "STRONG PASS"
        confidence = 9
    elif "PASS" in verdict_upper and "SKIP" not in verdict_upper:
        decision = "PASS"
        confidence = 7
    elif "FLAG" in verdict_upper:
        decision = "FLAG"
        confidence = 5
    else:
        decision = "SKIP"
        confidence = 3

    return {
        "ticker": ticker,
        "decision": decision,
        "confidence": confidence,
        "transcript": transcript,
        "num_rounds": 4,
    }


@timed
def run_analyst_session(
    stocks_with_puts: list[dict],
    macro_context: dict,
    vol_regime: dict,
    max_stocks: int = 15,
) -> dict:
    """
    Run the full analyst team session across all candidate stocks.
    Returns session transcript and final picks.
    """
    from utils import now_est

    stocks = stocks_with_puts[:max_stocks]
    log.info(f"🏢 Starting analyst session: {len(stocks)} stocks to discuss")

    session = {
        "timestamp": now_est(),
        "vix_regime": vol_regime.get("vix_regime"),
        "vix_current": vol_regime.get("vix_current"),
        "macro_summary": macro_context.get("summary"),
        "stocks_discussed": len(stocks),
        "discussions": [],
        "final_picks": [],
    }

    for i, stock in enumerate(stocks, 1):
        discussion = discuss_stock(stock, macro_context, vol_regime, i, len(stocks))
        session["discussions"].append(discussion)

        if discussion["decision"] in ("PASS", "STRONG PASS"):
            session["final_picks"].append({
                "ticker": stock["ticker"],
                "decision": discussion["decision"],
                "confidence": discussion["confidence"],
                "best_put": stock.get("best_put", {}),
                "alpha_score": stock["alpha_score"],
            })

    log.info(f"✅ Session complete: {len(session['final_picks'])} picks from {len(stocks)} discussed")
    return session
