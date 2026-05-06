"use client";
import { FinalPick } from "@/lib/types";

interface Props {
  picks: FinalPick[];
}

export default function PicksTable({ picks }: Props) {
  if (!picks.length) {
    return (
      <div className="dashboard-section" id="picks">
        <div className="section-header">
          <h3>🎯 Today&apos;s Picks</h3>
        </div>
        <div className="empty-state">
          <div className="empty-icon">📊</div>
          <p>No picks generated yet. The scan runs at 10am and 2pm EST.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard-section" id="picks">
      <div className="section-header">
        <h3>🎯 Today&apos;s Put Selling Picks</h3>
        <span className="count-badge">{picks.length} trades</span>
      </div>
      <div className="picks-grid">
        {picks.map((pick) => {
          const put = pick.best_put;
          const decisionClass = pick.decision === "STRONG PASS"
            ? "strong-pass" : pick.decision === "PASS" ? "pass" : "flag";

          return (
            <div key={pick.ticker} className="pick-card">
              <div className="card-header">
                <div>
                  <div className="ticker">{pick.ticker}</div>
                  <div className="company-name">AlphaScore: {pick.alpha_score}</div>
                </div>
                <span className={`decision-badge ${decisionClass}`}>{pick.decision}</span>
              </div>

              <div className="metrics-row">
                <div className="metric-item">
                  <div className="label">Strike</div>
                  <div className="value blue">${put?.strike || "—"}</div>
                </div>
                <div className="metric-item">
                  <div className="label">Delta</div>
                  <div className="value gold">{put?.delta || "—"}</div>
                </div>
                <div className="metric-item">
                  <div className="label">Buffer</div>
                  <div className="value green">{put?.buffer_pct ? `${put.buffer_pct}%` : "—"}</div>
                </div>
                <div className="metric-item">
                  <div className="label">Ann. ROC</div>
                  <div className="value green">{put?.annualized_roc_pct ? `${put.annualized_roc_pct}%` : "—"}</div>
                </div>
              </div>

              <div className="metrics-row">
                <div className="metric-item">
                  <div className="label">DTE</div>
                  <div className="value">{put?.dte || "—"}</div>
                </div>
                <div className="metric-item">
                  <div className="label">Premium</div>
                  <div className="value green">${put?.mid_price || "—"}</div>
                </div>
                <div className="metric-item">
                  <div className="label">IV</div>
                  <div className="value">{put?.iv ? `${put.iv}%` : "—"}</div>
                </div>
                <div className="metric-item">
                  <div className="label">Confidence</div>
                  <div className="value gold">{pick.confidence}/10</div>
                </div>
              </div>

              {put && (
                <div className="put-details">
                  <span className="contract">
                    {pick.ticker} {put.strike}P {put.expiration}
                  </span>
                  <span className="premium">
                    ${put.premium_per_contract}/contract
                  </span>
                </div>
              )}

              <div className="alpha-score-bar">
                <div
                  className="alpha-score-fill"
                  style={{ width: `${pick.alpha_score}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
