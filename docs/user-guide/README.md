# Use Cases & User Guide

TRIANGLE serves **8 distinct audiences** across trading, quantitative research, AI tooling, and open-source engineering. Each section distinguishes **currently implemented workflows** (`rc-private-beta-v1`) from **planned roadmap capabilities**.

---

## 1. Independent Traders
- **Current:** Open `/` for Indian benchmark context (`NIFTY 50`, `BANK NIFTY`, `SENSEX`) and offline-safe `^NSEI` news. Switch to `/india` to check IST market status, monthly expiry, validate symbols (e.g., `RELIANCE.NS`), estimate charges, and simulate trades in `PAPER MODE` (capped at ₹5,00,000 per order).
- **Planned:** Automated alerts and multi-year historical backtesting.

## 2. Options Traders
- **Current:** Use `/options` to build multi-leg strategies and inspect **Expiry Payoff**, entry cost, breakevens, max loss, and **Portfolio Greeks** (`Delta`, `Gamma`, `Theta`, `Vega`, `Rho`). Load CSV/JSON option-chain snapshots on `/india` for OI inspection without requiring broker credentials.
- **Planned:** Historical multi-leg **`IndiaFNOEngine`** backtesting across NSE expiry cycles (Milestone 4).

## 3. Quantitative Researchers
- **Current:** Run structured research plans inside **AI Research Desk** (`/desk`) using templates and BYOK LLM keys, inspect analytical payoff curves, and interact with the unified FastAPI OpenAPI surface (`http://127.0.0.1:8899/docs`).
- **Planned:** Point-in-time Indian F&O historical dataset ingestion and institutional-grade walk-forward reporting.

## 4. Strategy Developers
- **Current:** Test order sizing and post-charge profitability via the NFO F&O Charges & Margin Calculator and persistent **SQLite WAL** paper-trading ledger. Save custom strategy definitions inside `/paper-trading`.
- **Planned:** Automated paper-to-backtest comparison and deterministic replay harnesses.

## 5. Algorithmic Trading Learners
- **Current:** Explore real Indian market conventions (lot sizes, STT, stamp duty, GST, IST expiry dates, Greeks) safely with zero capital risk and transparent backend validation rules.
- **Planned:** Interactive guided tutorials covering spread construction and risk management.

## 6. AI Enthusiasts
- **Current:** Connect any supported **BYOK** LLM provider key locally in `/settings` and experiment with research-desk prompts, templates, and upstream skill workflows without vendor lock-in or platform subscriptions.
- **Planned:** Expanded India-specific quantitative research skills and multi-agent verification workflows.

## 7. FinTech Developers
- **Current:** Inspect a clean React 18 + TypeScript + Tailwind + ECharts + FastAPI + SQLite WAL architecture featuring strict Pydantic `extra="forbid"` schemas, honest data provenance badges, and lazy-loaded charting bundles.
- **Planned:** Expanded broker adapter abstractions (read-only first) and plugin documentation.

## 8. Open-Source Contributors
- **Current:** Review [CONTRIBUTING.md](../../CONTRIBUTING.md), [ROADMAP.md](../../ROADMAP.md), and [Development Guide](../development/README.md) to help triage private beta issues, add tests, harden Windows 11 scripts, or contribute documentation.
- **Planned:** Public issue triage board and community-driven Milestone 4 implementation once approved by project stewards.

---

> **Disclaimer:** TRIANGLE is for **research, education, and simulated PAPER trading only**. It is not a SEBI-registered investment adviser, broker, or live execution platform.
