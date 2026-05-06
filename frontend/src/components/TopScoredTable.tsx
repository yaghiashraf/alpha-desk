"use client";
import { TopScored } from "@/lib/types";

interface Props {
  stocks: TopScored[];
}

export default function TopScoredTable({ stocks }: Props) {
  if (!stocks.length) return null;

  return (
    <div className="dashboard-section" id="scored">
      <div className="section-header">
        <h3>📊 Top Scored Stocks</h3>
        <span className="count-badge">{stocks.length} stocks</span>
      </div>
      <div className="glass-card" style={{ overflowX: "auto" }}>
        <table className="scores-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Ticker</th>
              <th>Company</th>
              <th>Sector</th>
              <th>Price</th>
              <th>AlphaScore</th>
              <th>Upside</th>
            </tr>
          </thead>
          <tbody>
            {stocks.map((s, i) => (
              <tr key={s.ticker}>
                <td style={{ color: "var(--text-muted)" }}>{i + 1}</td>
                <td className="ticker-cell">{s.ticker}</td>
                <td>{s.name}</td>
                <td style={{ color: "var(--text-secondary)", fontSize: "0.75rem" }}>{s.sector}</td>
                <td style={{ fontFamily: "var(--font-mono)" }}>${s.price?.toFixed(2)}</td>
                <td>
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <div style={{
                      width: 60, height: 4, background: "rgba(255,255,255,0.05)",
                      borderRadius: 2, overflow: "hidden"
                    }}>
                      <div style={{
                        width: `${s.alpha_score}%`, height: "100%", borderRadius: 2,
                        background: s.alpha_score >= 75
                          ? "linear-gradient(90deg, #00d4ff, #00e676)"
                          : s.alpha_score >= 65
                            ? "linear-gradient(90deg, #448aff, #00d4ff)"
                            : "linear-gradient(90deg, #ffd740, #ffab40)",
                      }} />
                    </div>
                    <span style={{
                      fontFamily: "var(--font-mono)", fontWeight: 700,
                      color: s.alpha_score >= 75 ? "var(--accent-green)"
                        : s.alpha_score >= 65 ? "var(--accent-blue)" : "var(--accent-gold)"
                    }}>
                      {s.alpha_score}
                    </span>
                  </div>
                </td>
                <td style={{
                  fontFamily: "var(--font-mono)", fontWeight: 700,
                  color: s.upside_pct > 0 ? "var(--accent-green)" : "var(--accent-red)"
                }}>
                  {s.upside_pct > 0 ? "+" : ""}{s.upside_pct}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
