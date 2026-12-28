# 13 — Feature-by-Feature Verification Matrix

| Feature | UI Exists | Backend Exists | Integration Works | Tested | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Triangle Branding & Nav Rebrand | Yes | N/A | Yes | Yes | **WORKING** | `BrandMark.tsx`, `Layout.tsx`, 11 locales synced, Vitest `26/26 passed` |
| India Desk (`/india`) | Yes | Yes | Yes *(partial)* | Yes | **PARTIALLY WORKING** | Live browser verified `Live API`, `via FastAPI`, IST clock, expiry; symbol resolver still local |
| IST Market Status & Holiday Calendar | Yes | Yes | Yes | Yes | **WORKING** | `india_calendar.py`, `/api/triangle/market-status`, Python assertions passed |
| NSE/BSE Symbol Normalization | Yes | Yes | Local only in UI | Yes | **WORKING** | `india_config.py`, `frontend/src/lib/india.ts`, `/api/triangle/symbol` |
| INR (`₹` `en-IN`) Formatting | Yes | Yes | Yes | Yes | **WORKING** | `format_inr()`, `formatINR()`, verified lakh/crore grouping |
| NSE/BSE Cash Backtest (2+ yrs daily) | Yes | Yes | Yes | `py_compile` | **PARTIALLY WORKING** | `india_equity.py` + `yahoo`/`yfinance`/`india_broker` (up to 2,000 bars); full `pytest` not run |
| Walk-Forward & Holdout Forward Testing | Yes | Yes | Yes | `NOT VERIFIED` | **NOT VERIFIED** | `research_lab/studies.py` (`walk_forward`, `fold_boundaries`) exists; not run end-to-end |
| NFO F&O Charges & Margin Calculator | Yes | Yes | Yes | Yes | **WORKING** | `india_fno.py`, `/api/triangle/fno-charges`, `/api/triangle/margin`, browser verified |
| NFO Multi-Leg Backtest Engine (`BaseEngine`) | No | No | No | No | **NOT IMPLEMENTED** | Only standalone cost/margin/expiry math exists in `india_fno.py` |
| NSE F&O Universe Lot Sizes | Partial | Yes (72 syms) | Yes | Yes | **PARTIALLY WORKING** | `india_fno_universe.py` covers 5 indices + 67 stocks (not all ~180–200+ NSE F&O stocks) |
| Options Chain Analytics (PCR/Max Pain/Straddle) | Sample only | Yes | API only | Yes | **PARTIALLY WORKING** | `india_options_analytics.py` + `/api/triangle/options-analytics`; not wired into `OptionsLab.tsx` |
| Live NFO Option Chain Feed (Dhan v2) | No | Yes | Untested live | Parser only | **PARTIALLY WORKING** | `option_chain_feed.py` parser verified offline; no live Dhan token tested |
| Paper Trading (`PaperIndiaBroker`) | No | Yes | In-memory | Yes | **PARTIALLY WORKING** | Safety rails & charges verified; no DB persistence or UI order ticket |
| Upstream Paper/Shadow Ledger (`src/paper/`) | Yes | Yes | `NOT VERIFIED` | `NOT VERIFIED` | **NOT VERIFIED** | Upstream disk-backed ledger present; not executed with live Indian feeds |
| Live Brokers (Zerodha/Dhan/Fyers/Angel One) | Matrix only | `placeOrder` only | Untested live | Offline safety | **PARTIALLY WORKING** | `live_adapters.py` lacks cancel/modify/order-book/positions/OAuth refresh/WebSocket |
| India-Only Registry Filter (Roles/Templates/Skills) | No | Yes | API only | Yes | **WORKING** | `india_registry.py` (26/29 roles, 27/31 templates, 68/86 skills); UI picker not wired |
| `TRIANGLE_SYSTEM_PROMPT` Kernel Wiring | N/A | Yes | Yes | `py_compile` | **PARTIALLY WORKING** | `runtime.py:438-449` prepends prompt when `TRIANGLE_INDIA_ONLY=true`; untested with live LLM |
| Multi-User Auth / Accounts / RBAC / Billing | No | No | No | No | **NOT IMPLEMENTED** | Single shared API token model only |
| MCX Commodities Support | No | No | No | No | **NOT IMPLEMENTED** | Not present in repo |
| Public Marketing Website (GitHub Pages) | Yes | Static | Yes | Yes | **WORKING** | `https://betman170389.github.io/triangle-website/` (`HTTP/2 200`) |
