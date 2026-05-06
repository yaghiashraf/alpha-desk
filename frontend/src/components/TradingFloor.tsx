"use client";
import { useState, useEffect } from "react";

const ANALYSTS = [
  { key: "marcus", name: "Marcus Chen", role: "Chief Strategist", emoji: "🟢", color: "#00e676", initials: "MC" },
  { key: "sarah", name: "Sarah Williams", role: "Fundamentals", emoji: "🔵", color: "#448aff", initials: "SW" },
  { key: "raj", name: "Raj Patel", role: "Quant & Risk", emoji: "🟡", color: "#ffd740", initials: "RP" },
  { key: "elena", name: "Elena Rodriguez", role: "Technical", emoji: "🔴", color: "#ff5252", initials: "ER" },
  { key: "david", name: "David Kim", role: "Devil's Advocate", emoji: "⚪", color: "#b0bec5", initials: "DK" },
];

const CHATTER = [
  { agent: 0, msg: "VIX is softening — time to sell some premium." },
  { agent: 1, msg: "AAPL's forward PE is below the 5-year average. Looks cheap." },
  { agent: 2, msg: "Delta 0.22 on the Jun 195P. Numbers check out." },
  { agent: 3, msg: "Price holding the 200 SMA beautifully. Support is solid." },
  { agent: 4, msg: "What about WWDC event risk? That's 10 days before expiry." },
  { agent: 0, msg: "MSFT cloud numbers reaccelerating. Strong thesis." },
  { agent: 2, msg: "Annualized ROC of 11.7% — exceeds our 3% minimum easily." },
  { agent: 1, msg: "Balance sheet is pristine. FCF machine. Would love assignment." },
  { agent: 3, msg: "Golden cross intact on JPM. Financials catching a bid." },
  { agent: 4, msg: "EU antitrust overhang on MSFT — are we pricing that in?" },
];

interface Props {
  scanTimestamp?: string;
}

export default function TradingFloor({ scanTimestamp }: Props) {
  const [speakingIdx, setSpeakingIdx] = useState(-1);
  const [bubble, setBubble] = useState("");
  const [chatterIdx, setChatterIdx] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      const chat = CHATTER[chatterIdx % CHATTER.length];
      setSpeakingIdx(chat.agent);
      setBubble(chat.msg);
      setChatterIdx((i) => i + 1);

      // Clear bubble after delay
      setTimeout(() => {
        setSpeakingIdx(-1);
        setBubble("");
      }, 3500);
    }, 5000);

    return () => clearInterval(interval);
  }, [chatterIdx]);

  return (
    <div className="hero-section">
      <div className="hero-title-group">
        <h2>
          <span>AlphaDesk</span> Trading Floor
        </h2>
        <p className="hero-subtitle">
          AI analysts debating undervalued stocks and premium put-selling opportunities.
          {scanTimestamp && (
            <span style={{ display: "block", marginTop: 4, fontSize: "0.8rem", color: "var(--text-muted)" }}>
              Last scan: {scanTimestamp}
            </span>
          )}
        </p>
      </div>

      <div className="analyst-desk">
        {ANALYSTS.map((a, i) => (
          <div key={a.key} className={`analyst-avatar ${speakingIdx === i ? "speaking" : ""}`}>
            {/* Chat bubble */}
            {speakingIdx === i && bubble && (
              <div className="chat-bubble" style={{ borderColor: `${a.color}40` }}>
                {bubble}
              </div>
            )}
            <div
              className="avatar-circle"
              style={{
                borderColor: a.color,
                background: `${a.color}15`,
                animation: speakingIdx === i ? "float 1.5s ease-in-out infinite" : undefined,
              }}
            >
              <span style={{ fontSize: "0.75rem", fontWeight: 800, color: a.color }}>
                {a.initials}
              </span>
            </div>
            <span className="name">{a.name}</span>
            <span className="role" style={{ color: a.color }}>{a.role}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
