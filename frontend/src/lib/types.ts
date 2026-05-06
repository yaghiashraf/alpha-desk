/* ── AlphaDesk Data Types ── */

export interface PutContract {
  ticker: string;
  contract: string;
  expiration: string;
  dte: number;
  strike: number;
  bid: number;
  ask: number;
  mid_price: number;
  delta: number;
  iv: number;
  open_interest: number;
  buffer_pct: number;
  raw_roc_pct: number;
  annualized_roc_pct: number;
  break_even: number;
  collateral_per_contract: number;
  premium_per_contract: number;
  spot_price: number;
}

export interface ScoreBreakdown {
  analyst_consensus: number;
  pe_valuation: number;
  growth_value: number;
  balance_sheet: number;
  profitability: number;
  technical: number;
  macro_alignment: number;
  insider_short: number;
}

export interface StockOpportunity {
  ticker: string;
  name: string;
  sector: string;
  price: number;
  alpha_score: number;
  upside_pct: number;
  score_breakdown: ScoreBreakdown;
  best_put: PutContract;
  qualifying_puts: PutContract[];
}

export interface FinalPick {
  ticker: string;
  decision: string;
  confidence: number;
  best_put: PutContract;
  alpha_score: number;
}

export interface TopScored {
  ticker: string;
  name: string;
  sector: string;
  alpha_score: number;
  price: number;
  upside_pct: number;
}

export interface VolatilityData {
  vix_current: number;
  vix_prev_close: number;
  vix_change: number;
  vix_regime: "LOW" | "MEDIUM" | "HIGH";
  vix_trend: string;
  delta_min: number;
  delta_max: number;
  delta_target: number;
  vix_5d_history: number[];
  description: string;
}

export interface MacroData {
  fed_funds_rate: number | null;
  treasury_10y: number | null;
  treasury_2y: number | null;
  yield_spread_10y2y: number | null;
  unemployment_rate: number | null;
  rate_trend: string;
  yield_curve_inverted: boolean;
  summary: string;
}

export interface ScanData {
  scan_timestamp: string;
  scan_label: string;
  volatility: VolatilityData;
  macro: MacroData;
  total_stocks_scanned: number;
  candidates_count: number;
  picks: FinalPick[];
  all_opportunities: StockOpportunity[];
  top_scored: TopScored[];
}

export interface ChatMessage {
  agent: string;
  name: string;
  emoji: string;
  color: string;
  role?: string;
  message: string;
  round: number;
}

export interface Discussion {
  ticker: string;
  decision: string;
  confidence: number;
  transcript: ChatMessage[];
  num_rounds: number;
}

export interface AnalystSession {
  timestamp: string;
  vix_regime: string;
  vix_current: number;
  macro_summary: string;
  stocks_discussed: number;
  discussions: Discussion[];
  final_picks: FinalPick[];
}
