# 🏢 AlphaDesk — Agentic Options Premium Selling

A team of AI analysts collaboratively identify undervalued stocks and find premium cash-secured put selling opportunities.

**Live Dashboard**: [alpha-desk.vercel.app](https://alpha-desk.vercel.app)

## 🎯 What It Does

1. **Scans S&P 500** for undervalued stocks using multi-factor valuation (inspired by TipRanks + SimplyWall.St)
2. **Classifies VIX regime** to adapt delta targeting (low/medium/high vol)
3. **Filters options chains** for puts matching: 30-45 DTE, 0.15-0.35 delta, ≥7% buffer, ≥3% annualized ROC
4. **AI analyst team debates** each candidate (5 agents + moderator via Groq/Llama 3.3 70B)
5. **Publishes results** to an animated trading floor dashboard

## 🤖 The Analyst Team

| Agent | Role | Focus |
|-------|------|-------|
| 🟢 Marcus Chen | Chief Strategist | Macro alignment, portfolio fit |
| 🔵 Sarah Williams | Fundamental Analyst | Valuations, earnings quality |
| 🟡 Raj Patel | Quant & Risk | Greeks, probability, max loss |
| 🔴 Elena Rodriguez | Technical Analyst | Charts, support/resistance |
| ⚪ David Kim | Devil's Advocate | Challenges every thesis |

## ⏰ Schedule

- **10:00 AM EST** — Morning scan (Mon-Fri)
- **2:00 PM EST** — Afternoon scan (Mon-Fri)

## 📊 Screening Criteria

- **AlphaScore ≥ 60** (multi-factor valuation)
- **30-45 DTE** expiration window
- **Delta**: 0.15-0.35 (adjusted for VIX regime)
- **Buffer**: ≥ 7% below spot price
- **Annualized ROC**: ≥ 3%
- **No earnings** within 7 days

## 🛠 Tech Stack

- **Backend**: Python, yfinance, FRED API, Groq API
- **Frontend**: Next.js, TypeScript, Canvas animations
- **CI/CD**: GitHub Actions (scheduled scans)
- **Hosting**: Vercel

## 🚀 Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
python orchestrator.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### GitHub Secrets Required
- `ALPACA_API_KEY`, `ALPACA_API_SECRET`
- `GROQ_API_KEY`
- `FRED_API_KEY`
- `TWELVE_DATA_API_KEY`

---

⚠️ **Disclaimer**: Not financial advice. Options involve risk of loss.

