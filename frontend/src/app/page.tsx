"use client";

import { useState, useEffect } from "react";
import dynamic from "next/dynamic";
import { ScanData, AnalystSession } from "@/lib/types";
import { getDemoScanData, getDemoDiscussion } from "@/lib/fetchData";

// Dynamic imports for client-only components
const Skyline = dynamic(() => import("@/components/Skyline"), { ssr: false });
const TradingFloor = dynamic(() => import("@/components/TradingFloor"), { ssr: false });
const PicksTable = dynamic(() => import("@/components/PicksTable"), { ssr: false });
const AnalystPanel = dynamic(() => import("@/components/AnalystPanel"), { ssr: false });
const MacroDashboard = dynamic(() => import("@/components/MacroDashboard"), { ssr: false });
const TopScoredTable = dynamic(() => import("@/components/TopScoredTable"), { ssr: false });

const REPO_OWNER = "yaghiashraf";
const REPO_NAME = "alpha-desk";
const BRANCH = "master";

export default function Home() {
  const [scanData, setScanData] = useState<ScanData | null>(null);
  const [discussion, setDiscussion] = useState<AnalystSession | null>(null);
  const [clock, setClock] = useState("");
  const [isLive, setIsLive] = useState(false);

  // Clock
  useEffect(() => {
    const updateClock = () => {
      const now = new Date();
      const est = now.toLocaleString("en-US", {
        timeZone: "America/New_York",
        hour: "2-digit", minute: "2-digit", second: "2-digit",
        hour12: true,
      });
      setClock(est);

      // Check if market hours (9:30am - 4pm EST)
      const estDate = new Date(now.toLocaleString("en-US", { timeZone: "America/New_York" }));
      const h = estDate.getHours();
      const m = estDate.getMinutes();
      const day = estDate.getDay();
      setIsLive(day >= 1 && day <= 5 && ((h === 9 && m >= 30) || (h >= 10 && h < 16)));
    };
    updateClock();
    const interval = setInterval(updateClock, 1000);
    return () => clearInterval(interval);
  }, []);

  // Fetch data
  useEffect(() => {
    async function loadData() {
      try {
        const scanRes = await fetch(
          `https://raw.githubusercontent.com/${REPO_OWNER}/${REPO_NAME}/${BRANCH}/data/latest_scan.json`
        );
        if (scanRes.ok) {
          const data = await scanRes.json();
          setScanData(data);
        } else {
          setScanData(getDemoScanData());
        }
      } catch {
        setScanData(getDemoScanData());
      }

      try {
        const discRes = await fetch(
          `https://raw.githubusercontent.com/${REPO_OWNER}/${REPO_NAME}/${BRANCH}/data/analyst_discussion.json`
        );
        if (discRes.ok) {
          const data = await discRes.json();
          setDiscussion(data);
        } else {
          setDiscussion(getDemoDiscussion());
        }
      } catch {
        setDiscussion(getDemoDiscussion());
      }
    }
    loadData();
  }, []);

  const regime = scanData?.volatility?.vix_regime || "MEDIUM";
  const regimeClass = regime === "LOW" ? "low" : regime === "HIGH" ? "high" : "medium";

  return (
    <div className="app-container">
      {/* Animated NYC Skyline Background */}
      <Skyline />

      {/* Content Layer */}
      <div className="content-layer">
        {/* Header Bar */}
        <header className="header-bar">
          <div className="header-brand">
            <div>
              <h1>AlphaDesk</h1>
              <div className="subtitle">Agentic Premium Selling</div>
            </div>
          </div>
          <div className="header-meta">
            <span className={`regime-badge ${regimeClass}`}>
              VIX {scanData?.volatility?.vix_current ?? "—"} · {regime}
            </span>
            <span style={{
              display: "inline-flex", alignItems: "center", gap: 6,
              fontSize: "0.75rem", color: isLive ? "var(--accent-green)" : "var(--text-muted)",
            }}>
              <span style={{
                width: 6, height: 6, borderRadius: "50%",
                background: isLive ? "var(--accent-green)" : "var(--text-muted)",
                boxShadow: isLive ? "0 0 8px var(--accent-green)" : "none",
                animation: isLive ? "pulse-ring 2s infinite" : "none",
              }} />
              {isLive ? "MARKET OPEN" : "MARKET CLOSED"}
            </span>
            <span className="clock">{clock}</span>
          </div>
        </header>

        {/* Hero: Trading Floor with Analyst Avatars */}
        <TradingFloor scanTimestamp={scanData?.scan_timestamp} />

        {/* Macro Dashboard */}
        {scanData && (
          <MacroDashboard
            volatility={scanData.volatility}
            macro={scanData.macro}
            totalScanned={scanData.total_stocks_scanned}
            candidatesCount={scanData.candidates_count}
          />
        )}

        {/* Today's Picks */}
        {scanData && <PicksTable picks={scanData.picks} />}

        {/* Analyst Discussion */}
        {discussion && <AnalystPanel discussions={discussion.discussions} />}

        {/* Top Scored Stocks */}
        {scanData && <TopScoredTable stocks={scanData.top_scored} />}

        {/* Footer */}
        <footer className="footer">
          <p>AlphaDesk — AI-Powered Options Premium Analysis</p>
          <p style={{ marginTop: 4 }}>
            Scans at 10am & 2pm EST · S&P 500 Universe · Powered by Groq + Llama 3.3 70B
          </p>
          <p style={{ marginTop: 8, color: "var(--accent-gold)", fontSize: "0.65rem" }}>
            ⚠️ Not financial advice. Options involve risk of loss. Past performance ≠ future results.
          </p>
        </footer>
      </div>
    </div>
  );
}
