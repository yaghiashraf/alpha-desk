"use client";
import { useState, useEffect, useRef } from "react";
import { Discussion, ChatMessage } from "@/lib/types";

interface Props {
  discussions: Discussion[];
}

export default function AnalystPanel({ discussions }: Props) {
  const [activeIdx, setActiveIdx] = useState(0);
  const [visibleMsgs, setVisibleMsgs] = useState(0);
  const [isPlaying, setIsPlaying] = useState(true);
  const feedRef = useRef<HTMLDivElement>(null);
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  const active = discussions[activeIdx];
  const transcript = active?.transcript || [];

  useEffect(() => {
    setVisibleMsgs(0);
    setIsPlaying(true);
  }, [activeIdx]);

  useEffect(() => {
    if (!isPlaying || visibleMsgs >= transcript.length) return;
    timerRef.current = setTimeout(() => {
      setVisibleMsgs((v) => v + 1);
    }, 1800);
    return () => { if (timerRef.current) clearTimeout(timerRef.current); };
  }, [isPlaying, visibleMsgs, transcript.length]);

  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = feedRef.current.scrollHeight;
    }
  }, [visibleMsgs]);

  const showAll = () => { setVisibleMsgs(transcript.length); setIsPlaying(false); };
  const replay = () => { setVisibleMsgs(0); setIsPlaying(true); };

  if (!discussions.length) {
    return (
      <div className="discussion-panel">
        <div className="empty-state">
          <div className="empty-icon">💬</div>
          <p>No analyst discussions available yet. Run a scan to see the team in action.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="discussion-panel" id="discussions">
      <div className="section-header">
        <h3>💬 Analyst Floor Discussion</h3>
      </div>
      <div className="discussion-container">
        {/* Ticker tabs */}
        <div className="ticker-selector">
          {discussions.map((d, i) => (
            <button
              key={d.ticker}
              className={`ticker-tab ${i === activeIdx ? "active" : ""}`}
              onClick={() => setActiveIdx(i)}
            >
              {d.ticker}
              <span style={{ marginLeft: 6, fontSize: "0.6rem", opacity: 0.7 }}>
                {d.decision === "STRONG PASS" ? "🟢" : d.decision === "PASS" ? "🔵" : d.decision === "FLAG" ? "🟡" : "⚪"}
              </span>
            </button>
          ))}
        </div>

        {/* Header */}
        <div className="discussion-header">
          <h3>
            <span style={{ fontFamily: "var(--font-mono)", color: "var(--accent-blue)" }}>
              {active?.ticker}
            </span>
            {" "}— Round {Math.min(visibleMsgs > 0 ? transcript[visibleMsgs - 1]?.round || 1 : 1, 4)} of 4
          </h3>
          <div className="playback-controls">
            <button className="playback-btn" onClick={replay}>⟲ Replay</button>
            <button className={`playback-btn ${isPlaying ? "active" : ""}`}
              onClick={() => setIsPlaying(!isPlaying)}>
              {isPlaying ? "⏸ Pause" : "▶ Play"}
            </button>
            <button className="playback-btn" onClick={showAll}>⏭ Show All</button>
          </div>
        </div>

        {/* Chat Feed */}
        <div className="discussion-feed" ref={feedRef}>
          {transcript.slice(0, visibleMsgs).map((msg, i) => (
            <div
              key={i}
              className="chat-message"
              style={{ animationDelay: `${i * 0.1}s` }}
            >
              <div
                className="msg-avatar"
                style={{ borderColor: msg.color, color: msg.color }}
              >
                {msg.emoji}
              </div>
              <div className="msg-content">
                <div className="msg-header">
                  <span className="msg-name" style={{ color: msg.color }}>
                    {msg.name}
                  </span>
                  {msg.role && <span className="msg-role">{msg.role}</span>}
                  <span className="msg-round">R{msg.round}</span>
                </div>
                <div className="msg-text">{msg.message}</div>
              </div>
            </div>
          ))}

          {isPlaying && visibleMsgs < transcript.length && (
            <div className="chat-message" style={{ opacity: 0.5 }}>
              <div className="msg-avatar" style={{ borderColor: transcript[visibleMsgs]?.color || "#666" }}>
                {transcript[visibleMsgs]?.emoji || "💭"}
              </div>
              <div className="msg-content">
                <div className="msg-text loading-shimmer" style={{
                  height: 16, width: 200, borderRadius: 4, background:
                    "linear-gradient(90deg, rgba(255,255,255,0.03), rgba(255,255,255,0.08), rgba(255,255,255,0.03))",
                  backgroundSize: "200% 100%",
                }}>&nbsp;</div>
              </div>
            </div>
          )}

          {visibleMsgs >= transcript.length && active && (
            <div style={{
              textAlign: "center", padding: "16px", borderTop: "1px solid var(--border-subtle)",
              marginTop: 8
            }}>
              <span style={{
                display: "inline-block", padding: "6px 20px", borderRadius: 20,
                fontSize: "0.8rem", fontWeight: 700, letterSpacing: 1,
                background: active.decision === "STRONG PASS"
                  ? "rgba(0,230,118,0.15)" : active.decision === "PASS"
                    ? "rgba(0,212,255,0.15)" : "rgba(255,215,64,0.15)",
                color: active.decision === "STRONG PASS"
                  ? "#00e676" : active.decision === "PASS"
                    ? "#00d4ff" : "#ffd740",
                border: `1px solid ${active.decision === "STRONG PASS"
                  ? "rgba(0,230,118,0.4)" : active.decision === "PASS"
                    ? "rgba(0,212,255,0.4)" : "rgba(255,215,64,0.4)"}`,
              }}>
                VERDICT: {active.decision} — Confidence {active.confidence}/10
              </span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
