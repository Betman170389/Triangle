# 07 — Trading, Backtesting & Broker Audit (India Focus)

## Market Data & Exchange Support

| Segment | Historical Data | Live Data / Chains | Status |
| :--- | :--- | :--- | :--- |
| **NSE / BSE Cash (`.NS` / `.BO`)** | `yahoo` → `yfinance` → `india_broker` (up to `2,000` bars ≈ 8 yrs daily) → `local` | Yahoo delayed / broker history (`1m` paged in 8-day windows) | **PARTIALLY WORKING** |
| **NFO Index F&O** | Lot sizes & cost math for 5 indices (`NIFTY`, `BANKNIFTY`, `FINNIFTY`, `MIDCPNIFTY`, `NIFTYNXT50`) | Dhan HQ v2 option-chain fetcher written (`option_chain_feed.py`), **untested live** | **PARTIALLY WORKING** |
| **NFO Stock F&O** | 67 liquid stocks bundled in `india_fno_universe.py` (not all ~180–200+ NSE F&O stocks) | Not wired to live WebSocket/chain feed | **PARTIALLY WORKING** |
| **MCX Commodities** | Not implemented | Not implemented | **NOT IMPLEMENTED** |

## Backtesting & Forward Testing
- **Cash Equities (`agent/backtest/engines/india_equity.py`):** Models T+1 settlement, circuit bands (`2/5/10/20%`), default no-overnight short delivery, and full statutory costs (Brokerage, STT, NSE txn fee, SEBI fee, Stamp Duty, 18% GST, DP charge).
- **2+ Year Backtesting:** **Supported** on daily (`1d`) bars via `yahoo`/`yfinance` (no 2-year cap) and `india_broker` (`_MAX_BARS = 2000` ≈ 8 yrs daily).
- **Forward Testing:** `research_lab/studies.py` implements `walk_forward()` with locked holdouts; `agent/src/paper/` provides daily/minute paper & shadow trading.
- **Finding `TRD-01` (HIGH):** `india_fno.py` is a standalone cost/margin/expiry module, **not** yet a `BaseEngine` subclass for multi-leg historical NFO strategy backtesting.
- **Finding `TRD-02` (HIGH):** `ZerodhaKiteAdapter`, `DhanHQAdapter`, `FyersAdapter`, and `AngelOneAdapter` (`agent/src/brokers/live_adapters.py`) only implement `LIMIT` `placeOrder` — **missing** order modify, cancel, order-book sync, positions/holdings/funds sync, OAuth login/refresh, duplicate-order idempotency keys, and WebSocket feeds. All 4 are **`NOT VERIFIED` against live broker sandboxes**.
- **Finding `TRD-03` (HIGH):** Yahoo Finance is **not** licensed for commercial redistribution to paying external users.
- **Finding `TRD-04` (MEDIUM):** `NSE_HOLIDAYS` (2025–2026) and F&O lot sizes are hardcoded static tables; statutory charges and Thursday expiry rules can change via SEBI/NSE circulars and must be synced from exchange master files.
- **Finding `TRD-05` (MEDIUM):** `estimate_margin()` uses a simplified `12% SPAN + 3% Exposure` approximation — not true exchange SPAN margin (no hedge benefit calculation).
