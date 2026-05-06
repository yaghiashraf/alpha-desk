"use client";
import { VolatilityData, MacroData } from "@/lib/types";

interface Props {
  volatility: VolatilityData;
  macro: MacroData;
  totalScanned: number;
  candidatesCount: number;
}

export default function MacroDashboard({ volatility, macro, totalScanned, candidatesCount }: Props) {
  const regime = volatility.vix_regime;
  const regimeClass = regime === "LOW" ? "low" : regime === "HIGH" ? "high" : "medium";

  return (
    <div className="dashboard-section" id="macro">
      <div className="section-header">
        <h3>🏛️ Market Conditions</h3>
      </div>
      <div className="macro-grid">
        {/* VIX */}
        <div className="macro-card">
          <div className="macro-label">VIX Level</div>
          <div className="macro-value" style={{
            color: regime === "LOW" ? "var(--accent-green)"
              : regime === "HIGH" ? "var(--accent-red)" : "var(--accent-gold)"
          }}>
            {volatility.vix_current}
          </div>
          <div className="macro-sub">
            <span className={`regime-badge ${regimeClass}`} style={{ display: "inline-block", marginTop: 6 }}>
              {regime} VOL
            </span>
          </div>
        </div>

        {/* Delta Target */}
        <div className="macro-card">
          <div className="macro-label">Delta Range</div>
          <div className="macro-value" style={{ color: "var(--accent-blue)" }}>
            {volatility.delta_min}–{volatility.delta_max}
          </div>
          <div className="macro-sub">Target: Δ{volatility.delta_target}</div>
        </div>

        {/* Fed Rate */}
        <div className="macro-card">
          <div className="macro-label">Fed Funds Rate</div>
          <div className="macro-value" style={{ color: "var(--accent-purple)" }}>
            {macro.fed_funds_rate ?? "—"}%
          </div>
          <div className="macro-sub">{macro.rate_trend}</div>
        </div>

        {/* 10Y-2Y Spread */}
        <div className="macro-card">
          <div className="macro-label">10Y-2Y Spread</div>
          <div className="macro-value" style={{
            color: macro.yield_curve_inverted ? "var(--accent-red)" : "var(--accent-green)"
          }}>
            {macro.yield_spread_10y2y !== null ? `${macro.yield_spread_10y2y}%` : "—"}
          </div>
          <div className="macro-sub">
            {macro.yield_curve_inverted ? "⚠️ Inverted" : "✅ Normal"}
          </div>
        </div>

        {/* Stocks Scanned */}
        <div className="macro-card">
          <div className="macro-label">Universe Scanned</div>
          <div className="macro-value" style={{ color: "var(--accent-blue)" }}>
            {totalScanned}
          </div>
          <div className="macro-sub">S&P 500 + select</div>
        </div>

        {/* Candidates */}
        <div className="macro-card">
          <div className="macro-label">Candidates Found</div>
          <div className="macro-value" style={{ color: "var(--accent-green)" }}>
            {candidatesCount}
          </div>
          <div className="macro-sub">Passed all filters</div>
        </div>
      </div>
    </div>
  );
}
