# Verified Features

This document lists **only verified, implemented features** in the frozen release candidate [`rc-private-beta-v1`](../../CHANGELOG.md) (`e24bd5e79306037523377653cc35b2f26e48119d`). Planned features are tracked separately in [ROADMAP.md](../../ROADMAP.md) and are never presented as completed.

---

## India-First Core Workflows

### 1. India Desk (`/india`)
- **What it does:** Unified Indian market terminal displaying a 4-tile KPI ribbon (`PAPER MODE`, IST market status, Monthly Expiry date, configured broker adapters), NSE/BSE symbol resolver, NFO F&O Charges & Margin calculator, Option Chain panel, and Paper Order Ticket & Blotter.
- **Why it matters:** Brings Indian market conventions (IST, NSE/BSE/NFO, ₹, lot sizes, statutory charges) into a single Obsidian Dark workstation.
- **Who benefits:** Independent Indian traders, F&O traders, and quantitative researchers.
- **How to access:** Navigate to `http://127.0.0.1:5173/india`.
- **Current limitations:** Live market status is derived locally via IST calendar/clock rules; live broker execution is disabled; Dhan HQ v2 option-chain feed requires user credentials.

### 2. Market Pulse & Indian Indices (`/`)
- **What it does:** Displays Indian benchmark indices (`NIFTY 50`, `BANK NIFTY`, `SENSEX`) alongside a calm offline-safe Market News (`^NSEI`) panel.
- **Why it matters:** Removes legacy non-Indian defaults (`CSI 300`, `S&P 500`, `Hang Seng`) from the primary landing experience.
- **Who benefits:** All Indian market participants opening TRIANGLE for daily market context.
- **How to access:** Navigate to `http://127.0.0.1:5173/`.
- **Current limitations:** External feeds (such as `yfinance`) are best-effort/delayed and may return unavailable when offline. `/api/market/news` degrades gracefully (`HTTP 200`, `available: false`, `articles: []`).

### 3. NSE / BSE Symbol Resolver
- **What it does:** Resolves and validates Indian equity/index tickers (`.NS`, `.BO`, `^NSEI`, `^NSEBANK`, `^BSESN`, `^INDIAVIX`) with strict backend regex validation.
- **Why it matters:** Prevents malformed or non-Indian ticker errors before downstream chart, quote, or news calls.
- **Who benefits:** Traders switching across NSE, BSE, and benchmark symbols.
- **How to access:** Embedded inside **India Desk** (`/india`).
- **Current limitations:** Uses static/curated lookup and optional `TRIANGLE_FNO_UNIVERSE_FILE` CSV/JSON override rather than a live exchange master download.

### 4. NFO F&O Charges & Margin Calculator
- **What it does:** Estimates Indian brokerage, STT, exchange transaction charges, GST, SEBI turnover fee, and stamp duty for NFO F&O orders using strict backend Pydantic validation (`extra="forbid"`).
- **Why it matters:** Helps traders model real post-cost breakevens before entering simulated positions.
- **Who benefits:** Options sellers, buyers, futures traders, and strategy developers.
- **How to access:** Embedded inside **India Desk** (`/india`) and exposed via `/api/triangle/*`.
- **Current limitations:** Estimates are informational only and must be cross-checked against your broker's contract note; tax/exchange slabs can change.

### 5. Option Chain & CSV/JSON Snapshot Loader
- **What it does:** Displays option-chain strikes with provenance badges and supports manual **CSV/JSON snapshot uploads** with lazy-loaded ECharts OI visualizations.
- **Why it matters:** Allows offline or broker-free option-chain analysis while never fabricating live OI, PCR, or Max Pain data.
- **Who benefits:** Options traders who export snapshots or optionally connect read-only Dhan HQ v2 credentials.
- **How to access:** Inside **India Desk** (`/india`) under the Option Chain panel.
- **Current limitations:** Reports `broker_not_configured` when Dhan HQ v2 credentials are absent. Uploaded snapshots are permanently tagged as uploaded/snapshot data, never live.

---

## Simulated Execution & Quantitative Lab

### 6. Paper Trading Engine (`/india` & `/paper-trading`)
- **What it does:** Executes **PAPER-only** simulated orders, tracks net positions, average price, realized/unrealized P&L, deducts modeled Indian charges, and persists state in **SQLite WAL**.
- **Why it matters:** Enables safe strategy validation without risking real capital.
- **Who benefits:** New traders, strategy testers, and private beta participants.
- **How to access:** `/india` (Paper Order Ticket & Blotter) and `/paper-trading` (Accounts & Personal Strategies).
- **Current limitations:** Enforces a backend **₹5,00,000** default single-order safety cap. No live broker order placement exists. Fills are simulated, not exchange-matched.

### 7. Options Lab & Payoff Analysis (`/options`)
- **What it does:** Multi-leg strategy builder displaying **Expiry Payoff** chart, entry cost, breakevens, max loss, and **Portfolio Greeks** (Delta, Gamma, Theta, Vega, Rho).
- **Why it matters:** Visualizes risk/reward profiles and Greeks sensitivities before placing simulated trades.
- **Who benefits:** Options traders and quantitative learners.
- **How to access:** Navigate to `http://127.0.0.1:5173/options`.
- **Current limitations:** Uses analytical Black-Scholes-style assumptions; does not yet include the planned historical multi-leg `IndiaFNOEngine` backtester (Milestone 4).

### 8. AI Research Desk (`/desk`) & BYOK LLM Configuration
- **What it does:** Provides a structured research-question workflow with templates, recent runs, and run plans powered by user-supplied (**BYOK**) LLM API keys.
- **Why it matters:** Keeps AI costs and keys entirely under user control while reusing the upstream modular agent/skill runtime.
- **Who benefits:** Researchers, learners, AI enthusiasts, and developers.
- **How to access:** Navigate to `http://127.0.0.1:5173/desk`; configure keys at `/settings`.
- **Current limitations:** Requires your own LLM API key for AI execution; provider usage charges apply directly to your account.

### 9. Settings & Local-First Controls (`/settings`)
- **What it does:** Hosts the setup checklist, local API access status, and LLM Settings panel.
- **Why it matters:** Transparent onboarding and local configuration without external SaaS accounts.
- **Who benefits:** Every local user running TRIANGLE.
- **How to access:** Navigate to `http://127.0.0.1:5173/settings`.
- **Current limitations:** Single-user local workstation model; not designed for public multi-tenant hosting.

---

## Inherited / Upstream Quantitative Modules

TRIANGLE also preserves upstream capabilities accessible through the unified FastAPI runtime (`215+` routes) and sidebar navigation, including portfolio views, correlation analytics, personal strategies, and journal/session history. Some upstream modules still carry general/research-oriented labels and are reviewed ongoingly during India-first iterations.

---

## Explicit Exclusions (Not Yet Implemented)

- Historical multi-leg **`IndiaFNOEngine`** backtester (planned — see [`guides/india-fno-engine-spec.md`](../../guides/india-fno-engine-spec.md)).
- Live-money broker order execution.
- Multi-user SaaS authentication / cloud hosting.
- Native Windows 11 verification of `scripts/start_triangle.ps1`.
- Mobile native apps (responsive web UI only).
