# 01 — Repository Map & Technology Stack Inventory

## Top-Level File Distribution (`4,273` tracked files)

| Directory / File | Count | Role |
| :--- | ---: | :--- |
| `agent/` | 3,291 | Python backend, FastAPI server, ReAct agent kernel, Desk multi-agent framework, backtesting, paper trading, MCP server, tests |
| `frontend/` | 506 | React 19 + TypeScript + Vite + Tailwind web application |
| `wiki/` | 52 | Upstream static wiki/docs site |
| `desktop/` | 37 | Upstream desktop packaging wrapper |
| `assets/` | 34 | Images, including Triangle hero banner & live India Desk screenshot |
| `tools/` | 23 | CI gates (`ci_datetime_gate.py`, `ci_env_var_gate.py`, etc.) |
| `guides/` | 21 | User/developer guides including `guides/triangle-use-cases.md` |
| `.github/` | 11 | GitHub Actions workflows (6 workflow YAML files) |
| `zimaos/` | 3 | Upstream ZimaOS packaging |

## File Breakdown by Extension

| Extension | Files |
| :--- | ---: |
| `.py` | 2,969 |
| `.tsx` | 311 |
| `.md` | 438 |
| `.ts` | 147 |
| `.json` | 109 |
| `.yaml` / `.yml` | 119 |
| `.svg` / `.png` | 40 |
| `.csv` | 28 |
| `.mjs` / `.js` | 36 |
| `.html` | 17 |
| `.woff2` | 14 |

## Key Subsystems

- **Triangle India-Only Layer (Added):**
  - `agent/src/india_config.py` — Core defaults (`india_equity`, `NSE`, `^NSEI`, `INR`, `Asia/Kolkata`), `normalize_indian_symbol()`, `format_inr()`
  - `agent/src/india_calendar.py` — 2025–2026 NSE/BSE holidays, IST session checks, holiday expiry adjustment
  - `agent/src/india_fno_universe.py` — 5 indices + 67 liquid NSE F&O stock lot sizes
  - `agent/src/india_options_analytics.py` — PCR, Max Pain, ATM straddle, implied move, S/R, trading-days countdown
  - `agent/src/india_registry.py` — India-only filter for Desk roles (26/29), templates (27/31), skills (68/86)
  - `agent/src/triangle_prompts.py` — `TRIANGLE_SYSTEM_PROMPT` & `INDIAN_STARTER_PROMPTS`
  - `agent/src/brokers/india_broker.py` — Broker specs, safety config, `PaperIndiaBroker`, audit log
  - `agent/src/brokers/live_adapters.py` — Stdlib REST adapters (`ZerodhaKiteAdapter`, `DhanHQAdapter`, `FyersAdapter`, `AngelOneAdapter`)
  - `agent/src/brokers/option_chain_feed.py` — Dhan HQ v2 option-chain parser/fetcher + specs
  - `agent/src/api/triangle_routes.py` — `/api/triangle/*` FastAPI router
  - `frontend/src/pages/IndiaDesk.tsx` & `frontend/src/lib/triangleApi.ts` & `frontend/src/lib/india.ts`
- **Upstream Engine (`HKUDS/Vibe-Trading`, MIT):**
  - `agent/api_server.py` (FastAPI host), `agent/mcp_server.py` (MCP server)
  - `agent/backtest/engines/india_equity.py` (`IndiaEquityEngine`), `agent/backtest/loaders/india_broker_loader.py`
  - `agent/src/agent/`, `agent/src/kernel/`, `agent/src/desk/` (29 roles, 31 templates), `agent/src/skills/` (86 skills)
  - `agent/src/paper/` (paper/shadow trading ledger), `agent/src/research_lab/` (walk-forward & holdout studies)

## Technology Stack

- **Backend:** Python `>=3.11,<3.15`, FastAPI, Uvicorn, Pydantic, LangChain Core/OpenAI, Pandas, NumPy, SciPy, DuckDB, Scikit-learn, Exchange Calendars, SQLite (stdlib)
- **Frontend:** React 19, TypeScript 5.7, Vite 8, Tailwind CSS 3.4, ECharts 6, React Router 8, Zustand 5, i18next (11 locales), Vitest 5
- **Packaging / Infra:** Docker (3-stage hash-pinned build), Docker Compose, GitHub Actions (`test.yml`, `docker-build.yml`, `desktop-windows.yml`, `loader-health.yml`, `wiki.yml`, `wiki-deploy.yml`)

## Obsolete / Non-India / Duplicate Components to Clean Up

- Non-India equity engines (`china_a.py`, `korea_equity.py`, `vietnam_equity.py`, `taiwan_equity.py`, `brazil_equity.py`, `argentina_equity.py`)
- Non-India skills (18 excluded by `india_registry.py`: `edgar-sec-filings`, `hk-connect-flow`, `ashare-pre-st-filter`, `tushare`, `eastmoney`, `crypto-*`, `defi-*`, `okx-market`, `ccxt`, etc.)
- Upstream branding leftovers: `pyproject.toml` (`vibe-trading-ai`), `Dockerfile` labels (`Vibe-Trading`), `docker-compose.yml` (`vibe-trading`, `VIBE_TW_STOCK_DB`), `zimaos/`, `README_*.md` translations
