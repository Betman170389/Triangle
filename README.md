<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/branding/logo-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/branding/logo-light.svg">
  <img alt="TRIANGLE Logo" src="assets/branding/logo.svg" width="320">
</picture>

# TRIANGLE

### An India-First AI-Native Quantitative Trading Platform

*Part of the **Bharat Trading Skills** ecosystem · Local-First · BYOK · Simulated PAPER Trading Only*

<p align="center">
  <img src="https://img.shields.io/badge/status-private%20beta%20(rc--private--beta--v1)-FF5A1F?style=flat-square" alt="Status: Private Beta">
  <img src="https://img.shields.io/badge/mode-PAPER%20trading%20only-16161B?style=flat-square&logoColor=white" alt="Mode: PAPER Trading Only">
  <img src="https://img.shields.io/badge/architecture-local--first%20%7C%20BYOK-101014?style=flat-square" alt="Local-First | BYOK">
  <img src="https://img.shields.io/badge/markets-NSE%20%7C%20BSE%20%7C%20NFO-060608?style=flat-square" alt="Markets: NSE | BSE | NFO">
  <img src="https://img.shields.io/badge/license-MIT%20(upstream%20base)-2B2B33?style=flat-square" alt="License: MIT (upstream base)">
</p>

[Documentation](docs/README.md) · [Installation](docs/installation/README.md) · [Features](docs/features/README.md) · [Architecture](docs/architecture/README.md) · [API Reference](docs/api/README.md) · [Roadmap](ROADMAP.md) · [Security](SECURITY.md)

<br>

<img src="assets/branding/README-hero.png" alt="TRIANGLE — An India-First AI-Native Quantitative Trading Platform" width="100%">

</div>

---

> [!IMPORTANT]
> **Research & Simulated Trading Only.** TRIANGLE (`rc-private-beta-v1` @ `e24bd5e`) is a single-user, **local-first** quantitative research and **PAPER trading** workstation. Live-money broker execution is **disabled**, and a backend **₹5,00,000** safety cap is enforced on simulated orders. TRIANGLE is **not** a SEBI-registered investment adviser, broker, exchange-affiliated service, or institutional execution system.

---

## What is TRIANGLE?

Most open-source trading tools assume US equities, USD pricing, EST calendars, or cloud-hosted SaaS subscriptions. **TRIANGLE** re-engineers the open-source `HKUDS/Vibe-Trading` research stack into an **India-first, local-first, Obsidian Dark trading workstation** tailored for Indian market conventions.

- **Who it is built for:** Independent Indian traders, options traders, quantitative researchers, strategy developers, algorithmic trading learners, AI enthusiasts, FinTech developers, and open-source contributors.
- **Why India-first:** Standardizes **IST**, **NSE / BSE / NFO**, **₹** currency formatting, Indian benchmark indices (`NIFTY 50`, `BANK NIFTY`, `SENSEX`), monthly expiry awareness, and Indian statutory F&O charge estimation (brokerage, STT, exchange fees, GST, SEBI turnover fee, stamp duty).
- **Why local-first:** Runs entirely on `127.0.0.1` (`FastAPI` + `React/Vite` + `SQLite WAL`) with **zero telemetry** and zero mandatory cloud accounts.
- **Why AI-native (BYOK):** Plug in **your own LLM API key** in Settings to power the AI Research Desk and modular research skills — your keys and prompts stay under your control.
- **Why open-source-first:** Preserves upstream attribution (`LICENSE`, `NOTICE`) and welcomes community inspection, testing, and documentation contributions.

---

## Product Vision

**Available today (`rc-private-beta-v1`):** A unified, tested local workstation for Indian market overview, symbol resolution, F&O charge estimation, CSV/JSON option-chain analysis, Options Lab payoff/Greeks visualization, persistent SQLite WAL **PAPER trading**, and BYOK AI research workflows.

**Planned next (not yet implemented):** Historical multi-leg **`IndiaFNOEngine`** backtesting across NSE expiry cycles (Milestone 4 — see [`guides/india-fno-engine-spec.md`](guides/india-fno-engine-spec.md)), hardened read-only broker adapters (Milestone 5), and broader release readiness (Milestone 6). See [ROADMAP.md](ROADMAP.md) for details — no release dates are promised.

---

## Key Features (Verified in `rc-private-beta-v1`)

| Feature | What It Does | Why It Matters | Who Benefits | How to Access | Current Limitations |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **India Desk** | Unified Obsidian Dark terminal with 4-tile KPI ribbon (`PAPER MODE`, IST market status, Monthly Expiry, configured broker adapters). | Consolidates Indian market workflows in one dense, readable workspace. | Indian traders & quants | `/india` | Market status is IST clock/calendar-based; live broker execution is disabled. |
| **Market Pulse & Indices** | Displays `NIFTY 50`, `BANK NIFTY`, and `SENSEX` benchmarks plus an offline-safe Market News (`^NSEI`) panel. | Replaces non-Indian defaults with relevant domestic benchmarks. | All users | `/` | External feeds (e.g., `yfinance`) are best-effort/delayed; offline news degrades calmly (`available: false`). |
| **NSE / BSE Symbol Resolver** | Validates Indian tickers (`.NS`, `.BO`, `^NSEI`, `^NSEBANK`, `^BSESN`, `^INDIAVIX`) via strict backend regex. | Prevents malformed symbols before downstream API calls. | Traders & developers | `/india` | Uses curated lookup and optional `TRIANGLE_FNO_UNIVERSE_FILE` CSV/JSON override. |
| **NFO F&O Charges & Margin Calculator** | Models brokerage, STT, exchange transaction fees, GST, SEBI fee, and stamp duty with `extra="forbid"` validation. | Reveals post-cost breakevens before entering simulated positions. | F&O traders & learners | `/india` | Estimates are informational only; verify against broker contract notes. |
| **Option Chain & CSV/JSON Snapshots** | Displays strikes and lazy-loaded ECharts OI charts; accepts manual CSV/JSON uploads with provenance labels. | Enables option-chain analysis without forcing broker credentials. | Options traders | `/india` → Option Chain | Reports `broker_not_configured` when Dhan HQ v2 credentials are absent; uploads are never labeled live. |
| **Paper Trading (SQLite WAL)** | Executes **PAPER-only** simulated orders, tracks positions & P&L, deducts modeled charges, and persists across restarts. | Safe, auditable practice with zero capital risk. | New & experienced traders | `/india`, `/paper-trading` | Backend **₹5,00,000** single-order safety cap; simulated fills only. |
| **Options Lab & Payoff Analysis** | Multi-leg builder showing **Expiry Payoff** curve, entry cost, breakevens, max loss, and **Portfolio Greeks**. | Visualizes risk/reward and Greeks sensitivities analytically. | Options traders & learners | `/options` | Analytical model only; historical multi-leg backtester is planned for M4. |
| **AI Research Desk (BYOK)** | Structured research question form, templates, recent runs, and run plans using user-supplied LLM keys. | Keeps AI usage transparent and vendor-independent. | Researchers & AI enthusiasts | `/desk` | Requires your own LLM API key; provider billing applies directly to you. |
| **Settings & Local-First Controls** | Setup checklist, local API access panel, and LLM Settings UI bound to `127.0.0.1`. | Simple onboarding with no SaaS account required. | Every local user | `/settings` | Single-user local workstation; not hardened for public multi-user hosting. |

> Full feature breakdown: [`docs/features/README.md`](docs/features/README.md) · Backend safety rules: [`docs/security/README.md`](docs/security/README.md)

---

## Product Screenshots

All screenshots below were captured **directly from the running TRIANGLE application** (`http://127.0.0.1:5173`, Obsidian Dark mode, zero console errors) — no AI-generated mockups.

### India Desk (`/india` — Desktop `1440×900`)
*Compact 4-tile KPI ribbon (`PAPER MODE`, IST market status, Monthly Expiry, configured broker adapters), NSE/BSE Symbol Resolver, NFO F&O Charges & Margin Calculator, and Paper Order Ticket & Blotter.*

![TRIANGLE India Desk Desktop](assets/screenshots/india-desk-desktop.png)

### Main Dashboard & Market Pulse (`/` — Desktop `1440×900`)
*Indian benchmark indices (`NIFTY 50`, `BANK NIFTY`, `SENSEX`) paired with the graceful offline Market News (`^NSEI`) panel.*

![TRIANGLE Main Dashboard Desktop](assets/screenshots/dashboard-home-desktop.png)

### Options Lab — Strategy Builder & Expiry Payoff (`/options` — Desktop `1440×900`)
*Multi-leg strategy payoff chart with entry cost, breakevens, and max loss calculation.*

![TRIANGLE Options Lab Desktop](assets/screenshots/options-lab-desktop.png)

### Options Lab — Portfolio Greeks (`/options` — Desktop `1440×900`)
*Settled Expiry Payoff chart alongside computed Delta, Gamma, Theta, Vega, and Rho metrics.*

![TRIANGLE Options Lab Greeks Desktop](assets/screenshots/options-lab-greeks-desktop.png)

### Paper Trading (`/paper-trading` — Desktop `1440×900`)
*Accounts and Personal Strategies tabs, account snapshot, and new paper account controls.*

![TRIANGLE Paper Trading Desktop](assets/screenshots/paper-trading-desktop.png)

### AI Research Desk (`/desk` — Desktop `1440×900`)
*Structured research question workflow, templates, recent runs, and run plan panel (BYOK LLM).*

![TRIANGLE AI Research Desk Desktop](assets/screenshots/ai-research-desk-desktop.png)

### Settings & Local API Setup (`/settings` — Desktop `1440×900`)
*Setup checklist, local API access status, and Bring Your Own Key (BYOK) LLM configuration.*

![TRIANGLE Settings Desktop](assets/screenshots/settings-desktop.png)

### Mobile Responsive Layout (`/india` — Mobile `390×844`)
*Collapsed navigation header, 2×2 KPI grid, and vertically stacked Symbol Resolver and F&O Calculator.*

<p align="center">
  <img src="assets/screenshots/india-desk-mobile.png" alt="TRIANGLE India Desk Mobile" width="320">
</p>

---

## Quickstart

TRIANGLE runs locally on **Python 3.11/3.12** and **Node.js 20/22**.

```bash
git clone https://github.com/Betman170389/Triangle.git
cd Triangle
git checkout rc-private-beta-v1
```

| Platform | Startup Command | Verification Status |
| :--- | :--- | :--- |
| **Linux / Ubuntu** | `bash scripts/start_triangle.sh` | Verified on Ubuntu 24.04 |
| **macOS** | `bash scripts/start_triangle.sh` | POSIX script supported (not hardware-tested here) |
| **Windows 11** | `powershell -ExecutionPolicy Bypass -File scripts\start_triangle.ps1` | Script hardened (`npm ci` check); **not yet verified on native Windows 11** |

Open **`http://127.0.0.1:5173`** in your browser once started.

> **BYOK Cost Note:** AI features are optional and use **your own API key**. Requests made through your key may incur provider charges. Never commit `.env`, API keys, or broker credentials.

Complete step-by-step instructions (including shutdown, restart, SQLite backup/restore, troubleshooting, and uninstallation): [**`docs/installation/README.md`**](docs/installation/README.md).

---

## Architecture at a Glance

One authoritative FastAPI backend (`agent/src/api_server.py`, `215+` routes) serves one React 18 + TypeScript + Tailwind + ECharts frontend (`frontend/`), backed by local **SQLite WAL** persistence.

See the full architecture documentation with **5 Mermaid diagrams** (system overview, request flow, paper order lifecycle, AI provider integration, and local runtime flow): [**`docs/architecture/README.md`**](docs/architecture/README.md).

---

## Use Cases

Practical workflows documented for all 8 audiences in [**`docs/user-guide/README.md`**](docs/user-guide/README.md):

1. Independent Traders · 2. Options Traders · 3. Quantitative Researchers · 4. Strategy Developers · 5. Algorithmic Trading Learners · 6. AI Enthusiasts · 7. FinTech Developers · 8. Open-Source Contributors.

---

## Roadmap & Status

- **Completed:** M1 (Trust & Validation Hotfix), M2 (Unified Runtime & India Localization), M2.1 (Stabilization & Verification), M3A–M3D (Obsidian Design System, SQLite WAL Paper Trading, Option Chain Provenance, Lazy ECharts), and RC Freeze (`rc-private-beta-v1` @ `e24bd5e`).
- **Current:** Controlled single-user private beta, native Windows 11 verification, and trader feedback triage.
- **Planned:** M4 (`IndiaFNOEngine` backtester), M5 (advanced broker integrations & security hardening), M6 (broader beta & release readiness).

Full details: [**`ROADMAP.md`**](ROADMAP.md) · History: [**`CHANGELOG.md`**](CHANGELOG.md).

---

## Contributing & Governance

- [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) · [SUPPORT.md](SUPPORT.md) · [GOVERNANCE.md](GOVERNANCE.md)
- Developer guide & test commands: [`docs/development/README.md`](docs/development/README.md)
- Private beta tester guide: [`guides/private-beta-tester-guide.md`](guides/private-beta-tester-guide.md)

---

## License, Attribution & Disclaimer

- **Upstream License & Notices:** TRIANGLE builds on [`HKUDS/Vibe-Trading`](https://github.com/HKUDS/Vibe-Trading). The existing root [`LICENSE`](LICENSE) (MIT License, `Copyright (c) 2026 Vibe-Trading Contributors`) and [`NOTICE`](NOTICE) (including Apache 2.0 `qlib158`, formula references, and SIL OFL 1.1 font notices) are preserved unchanged. Any licensing updates for TRIANGLE-original additions remain subject to founder review.
- **No Financial Advice / No Affiliation:** TRIANGLE is an open-source research and **PAPER trading** software project. It is not affiliated with NSE, BSE, MCX, SEBI, or any brokerage firm, and does not provide investment advice or live-money execution. Trading futures, options, and equities involves substantial risk of financial loss.
