<p align="center">
  <img src="assets/triangle/triangle-banner.jpg" alt="Triangle — AI-Native Trading & Quant Research for Indian Markets" width="100%" />
</p>

<p align="center">
  <strong>AI-native trading, backtesting, and quantitative research platform built exclusively for Indian traders.</strong>
</p>

<p align="center">
  <a href="https://betman170389.github.io/triangle-website/"><img src="https://img.shields.io/badge/Live%20Website-triangle--website-F97316?style=for-the-badge&logo=githubpages&logoColor=white" alt="Live Website" /></a>
  <img src="https://img.shields.io/badge/Markets-NSE%20%7C%20BSE%20%7C%20NFO-0F172A?style=for-the-badge" alt="Markets: NSE BSE NFO" />
  <img src="https://img.shields.io/badge/Timezone-IST%20(UTC%2B5%3A30)-F97316?style=for-the-badge" alt="Timezone: IST" />
  <img src="https://img.shields.io/badge/Currency-INR%20(%E2%82%B9)-1E3A8A?style=for-the-badge" alt="Currency: INR" />
  <img src="https://img.shields.io/badge/Stack-FastAPI%20%2B%20React%2019-059669?style=for-the-badge" alt="Stack" />
  <img src="https://img.shields.io/badge/Base%20License-MIT-334155?style=for-the-badge" alt="MIT License" />
</p>

<p align="center">
  <a href="https://betman170389.github.io/triangle-website/"><b>🌐 Live Website</b></a> •
  <a href="#-live-product-preview">Preview</a> •
  <a href="#-real-world-use-cases">Use Cases</a> •
  <a href="#-architecture">Architecture</a> •
  <a href="#-indian-broker-support">Brokers</a> •
  <a href="#-api-reference">API</a> •
  <a href="#-quickstart">Quickstart</a>
</p>

> **Product Website & Launch Film:** Watch the **1:54 Triangle Launch Film (Hinglish Voiceover · AI Keynote Visuals · 124 BPM BGM)** and explore interactive features, use cases, and the F&amp;O charges calculator at **https://betman170389.github.io/triangle-website/** (or open [`assets/triangle/triangle-launch-video.mp4`](assets/triangle/triangle-launch-video.mp4) directly).

---

## ▲ What Is Triangle?

Most AI trading tools are built for US stocks or crypto — ignoring Indian settlement rules, statutory taxes, F&O lot sizes, and IST market hours. **Triangle** re-engineers the open-source MIT engine [`HKUDS/Vibe-Trading`](https://github.com/HKUDS/Vibe-Trading) **exclusively for Indian markets (NSE, BSE & NFO)**:

- **IST-Native Sessions (`09:15–15:30 IST`)** — Built-in NSE/BSE holiday calendar (2025–2026), pre-open awareness (`09:00–09:15`), and automatic holiday-adjusted F&O expiry shifting.
- **Exact Indian Cost Modeling (`₹`)** — Realistic Brokerage, STT, NSE transaction charges, SEBI turnover fee, Stamp Duty, 18% GST, and DP charge modeling across both **cash equities** and **F&O**.
- **Paper-First Safety Rails** — Every broker order passes through a global kill switch, per-order INR value cap, IST market-hours gate, explicit `allow_live_orders` opt-in, and an immutable audit log.
- **Indian Rupee Formatting (`en-IN`)** — All metrics, margins, and P&L render natively with lakh/crore grouping (e.g., `₹2,81,250`).

---

## 📸 Live Product Preview

<p align="center">
  <img src="assets/triangle/india-desk-live.png" alt="Triangle India Desk running live with FastAPI backend" width="100%" />
</p>
<p align="center">
  <sub><b>Triangle India Desk (<code>/india</code>)</b> running live against FastAPI — showing IST session status, holiday-adjusted monthly expiry, NSE/BSE symbol resolution (<code>TCS → TCS.NS</code>), real-time NFO F&amp;O statutory charges &amp; margin calculation (<code>via FastAPI</code>), Indian broker readiness, and starter AI workflows.</sub>
</p>

---

## 🎯 Real-World Use Cases

### 1. NIFTY 50 & BSE Cash-Equity Strategy Backtesting
> *"Backtest a 20/50 EMA crossover on `RELIANCE.NS`, `TCS.NS`, and `HDFCBANK.NS` over the past 2 years with realistic Indian delivery charges and compare against `^NSEI`."*

- Uses [`IndiaEquityEngine`](agent/backtest/engines/india_equity.py) with **T+1 settlement**, configurable **circuit bands (2% / 5% / 10% / 20%)**, and default no-overnight retail short delivery.
- Deducts the full statutory cost stack (STT, NSE txn charge, SEBI fee, Stamp Duty, 18% GST, DP charge) so backtest returns reflect real post-cost P&L.

### 2. BANKNIFTY & NIFTY Expiry Structure Analysis
> *"Analyze the current NIFTY options chain: compute PCR, Max Pain, ATM straddle implied move, and key Call/Put OI support and resistance."*

- Powered by [`india_options_analytics.py`](agent/src/india_options_analytics.py) — computes **Put-Call Ratio (OI & Volume)**, **Max Pain strike**, **ATM straddle price & implied move %**, **Call/Put OI walls**, and **IST trading days to expiry**.

### 3. Pre-Trade NFO F&O Charges & Margin Budgeting
> *"Calculate itemized charges and estimated SPAN + Exposure margin for 2 lots of NIFTY Futures or selling 1 lot of NIFTY Options."*

- Interactive calculator on **India Desk** (`/india`) and REST endpoints (`/api/triangle/fno-charges`, `/api/triangle/margin`) backed by [`india_fno.py`](agent/backtest/engines/india_fno.py).
- Distinguishes **long options (premium only)** from **futures and short options (SPAN + Exposure approximation)** and uses configurable lot sizes (`NIFTY: 75`, `BANKNIFTY: 30`, `FINNIFTY: 65`, `MIDCPNIFTY: 120`, `NIFTYNXT50: 25`).

### 4. Safe Paper Trading Before Going Live
> *"Run a simulated NSE equity or NFO trade during market hours with automatic charge deduction and full reasoning audit trail."*

- [`PaperIndiaBroker`](agent/src/brokers/india_broker.py) tracks INR cash balance, average entry price, realized P&L after charges, and an immutable audit log of **every accepted and rejected order**.

### 5. NSE Sector Rotation & Factor Research
> *"Compare 90-day relative strength across IT (`TCS.NS`), Banking (`HDFCBANK.NS`), Pharma (`SUNPHARMA.NS`), and Auto (`M&M.NS`)."*

- Leverages the underlying Alpha Zoo, Research Lab, and multi-agent Desk inherited from `HKUDS/Vibe-Trading`, paired with Triangle's India-only prompts in [`triangle_prompts.py`](agent/src/triangle_prompts.py).

### 6. Multi-Broker Order Dispatch (Opt-In Only)
> *"Route validated limit orders through Zerodha Kite Connect, Dhan HQ, Fyers API v3, or Angel One SmartAPI — strictly behind Triangle's risk gates."*

- Stdlib-only REST adapters in [`live_adapters.py`](agent/src/brokers/live_adapters.py) enforce 5 hard checks before any network call: `allow_live_orders=True`, kill switch off, INR order cap, IST market hours, and required credentials present.

---

## 🏗 Architecture

```mermaid
flowchart LR
    UI["React + Vite Frontend\nTriangle India Desk (/india)"]
    API["FastAPI Router\n/api/triangle/*"]
    CORE["India Core\nConfig · Calendar · F&O\nOptions Analytics · Prompts"]
    RISK["Safety Gate\nKill Switch · INR Cap\nIST Hours · Audit Log"]
    PAPER["PaperIndiaBroker\n(Default Active)"]
    LIVE["Live REST Adapters\nZerodha · Dhan\nFyers · Angel One"]

    UI -->|"JSON + Live API\n(with local fallback)"| API
    API --> CORE
    API --> RISK
    RISK --> PAPER
    RISK -->|"allow_live_orders=True"| LIVE
```

| Layer | File | Purpose |
| :--- | :--- | :--- |
| **India Defaults** | [`agent/src/india_config.py`](agent/src/india_config.py) | `india_equity`, `NSE`, `^NSEI`, `INR`/`₹`, `Asia/Kolkata`, `normalize_indian_symbol()`, `format_inr()` |
| **Trading Calendar** | [`agent/src/india_calendar.py`](agent/src/india_calendar.py) | 2025–2026 NSE/BSE holidays, IST session check, holiday expiry shift |
| **Cash Equity Engine** | [`agent/backtest/engines/india_equity.py`](agent/backtest/engines/india_equity.py) | T+1 delivery, circuit bands, Indian statutory cost stack |
| **NFO F&O Engine** | [`agent/backtest/engines/india_fno.py`](agent/backtest/engines/india_fno.py) | Configurable lot sizes, holiday-adjusted expiry, futures/options charges, SPAN+Exposure margin |
| **Options Analytics** | [`agent/src/india_options_analytics.py`](agent/src/india_options_analytics.py) | PCR (OI & Volume), Max Pain, ATM straddle, implied move, S/R strikes |
| **Broker & Safety** | [`agent/src/brokers/india_broker.py`](agent/src/brokers/india_broker.py) | Unified specs, risk config, `PaperIndiaBroker`, immutable audit trail |
| **Live Adapters** | [`agent/src/brokers/live_adapters.py`](agent/src/brokers/live_adapters.py) | Zerodha Kite, Dhan HQ, Fyers v3, Angel One SmartAPI REST clients |
| **India Prompts** | [`agent/src/triangle_prompts.py`](agent/src/triangle_prompts.py) | India-exclusive system prompt & starter workflows |
| **FastAPI Routes** | [`agent/src/api/triangle_routes.py`](agent/src/api/triangle_routes.py) | `/api/triangle/*` endpoints mounted in [`agent/api_server.py`](agent/api_server.py) |
| **Web Dashboard** | [`frontend/src/pages/IndiaDesk.tsx`](frontend/src/pages/IndiaDesk.tsx) | Dedicated `/india` workspace with live API indicator & offline fallback |
| **API Client & Lib** | [`frontend/src/lib/triangleApi.ts`](frontend/src/lib/triangleApi.ts), [`india.ts`](frontend/src/lib/india.ts) | Typed client, `en-IN` INR formatter, symbol normalizer |

---

## 🔌 Indian Broker Support

| Broker | Segments | Status | Local Env Variables |
| :--- | :--- | :--- | :--- |
| **Triangle Paper Broker** | NSE, BSE, NFO | 🟢 **Default Active** | Built-in (no keys required) |
| **Zerodha Kite Connect** | NSE, BSE, NFO | 🟡 **Adapter Ready** | `KITE_API_KEY`, `KITE_API_SECRET`, `KITE_ACCESS_TOKEN` |
| **Dhan HQ** | NSE, BSE, NFO | 🟡 **Adapter Ready** | `DHAN_CLIENT_ID`, `DHAN_ACCESS_TOKEN` |
| **Fyers API v3** | NSE, BSE, NFO | 🟡 **Adapter Ready** | `FYERS_APP_ID`, `FYERS_SECRET_KEY`, `FYERS_ACCESS_TOKEN` |
| **Angel One SmartAPI** | NSE, BSE, NFO | 🟡 **Adapter Ready** | `ANGEL_API_KEY`, `ANGEL_JWT_TOKEN`, `ANGEL_CLIENT_ID` |

> **Security:** Broker credentials are read strictly from local environment variables. Never commit `.env` files or API tokens to GitHub.

---

## 🌐 API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/triangle/defaults` | Market, exchange, currency, IST hours, lot sizes, universe & starter prompts |
| `GET` | `/api/triangle/symbol?symbol=TCS&exchange=NSE` | Normalize bare ticker or index alias (`NIFTY 50`, `BANKNIFTY`, `SENSEX`) |
| `GET` | `/api/triangle/market-status` | Live IST open / pre-open / closed status & next trading day |
| `GET` | `/api/triangle/expiry?year=2026&month=12` | Holiday-adjusted monthly F&O expiry date |
| `POST` | `/api/triangle/fno-charges` | Itemized INR brokerage, STT, NSE txn, SEBI fee, Stamp Duty & GST |
| `POST` | `/api/triangle/margin` | Estimated SPAN + Exposure margin (or option premium) in INR |
| `POST` | `/api/triangle/options-analytics` | PCR, Max Pain, ATM straddle, implied move & OI support/resistance |
| `GET` | `/api/triangle/brokers` | Supported Indian brokers & required environment variable names |

---

## 🚀 Quickstart

### 1. Configure Environment
```bash
cp agent/.env.example agent/.env
# Add your LLM key (OPENROUTER_API_KEY / OPENAI_API_KEY / ANTHROPIC_API_KEY)
# Keep TRIANGLE_PAPER_MODE=true while testing
```

### 2. Start Backend (FastAPI on port `8899`)
```bash
# Full backend (requires installing project dependencies)
pip install -e ".[dev]"
uvicorn agent.api_server:app --host 127.0.0.1 --port 8899
```

### 3. Start Frontend (Vite on port `5173`)
```bash
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173
```

Open **`http://localhost:5173/india`** to launch **Triangle India Desk**.

---

## ✅ Verification Status

- **Frontend TypeScript & Build:** `npm run build` (`tsc -b && vite build`) — **Passed**
- **Frontend Tests (Vitest):** `Layout.test.tsx` (18/18) + `Navigation.test.tsx` (8/8) — **26 / 26 Passed**
- **Backend Python Core:** All 7 India modules (`india_config`, `india_calendar`, `india_fno`, `india_broker`, `live_adapters`, `india_options_analytics`, `triangle_prompts`) — **`py_compile` + unit assertions Passed**
- **Live Browser Check:** Verified `India Desk · Triangle` rendering live against FastAPI (`Live API`, `via FastAPI`, IST clock, `2026-12-31` expiry, `TCS → TCS.NS`)

---

## 📚 Additional Documentation

- [`TRIANGLE_INDIA_PLAN.md`](TRIANGLE_INDIA_PLAN.md) — Phased build checklist & completed milestones
- [`README_UPSTREAM.md`](README_UPSTREAM.md) — Original upstream `HKUDS/Vibe-Trading` documentation
- [`LICENSE`](LICENSE) & [`NOTICE`](NOTICE) — MIT License preserved in full

---

## ⚖️ Disclaimer

Triangle is software for **quantitative research, education, backtesting, and workflow automation**. It is **not** SEBI-registered investment advice, and past backtest performance does not guarantee future returns. Always verify NSE/BSE holiday calendars, F&O lot sizes, and statutory charge rates against the latest exchange circular and your broker's schedule before live execution.

<p align="center">
  <sub>Built in India for Indian traders. <b>▲ Triangle</b></sub>
</p>
