# Future Scope Specification — Multi-Leg `IndiaFNOEngine(BaseEngine)` (Milestone 4)

> **Status:** Design Specification Only — **Do NOT implement until Milestone 4 is explicitly approved.**

## Objective
Extend `agent/backtest/engines/india_fno.py` from standalone cost/margin helpers into a full **`IndiaFNOEngine(BaseEngine)`** capable of backtesting multi-leg NSE/NFO strategies (Strangles, Iron Condors, Vertical Spreads, Calendars) across 2+ years of historical data.

## Reusable Existing Modules
- `agent/backtest/engines/india_equity.py` (`IndiaEquityEngine(BaseEngine)`) — template for T+1/circuit/statutory rules
- `agent/backtest/engines/options_portfolio.py` (48 KB) — multi-leg portfolio payoff & Greek aggregation
- `agent/backtest/engines/option_strategies.py` (16.5 KB) — standard leg builders
- `agent/src/india_fno_universe.py` — dynamic CSV/JSON lot-size overrides (`TRIANGLE_FNO_UNIVERSE_FILE`)
- `agent/src/india_calendar.py` — IST trading calendar & expiry adjustments

## Planned Architecture
1. **Instrument & Contract Model:** `(underlying, expiry, strike, option_type, lot_size)` with holiday-shifted weekly/monthly expiry resolution.
2. **Multi-Leg Execution & Margin:** Track combined net delta/margin with explicit hedge-benefit toggle (compared against naked 15% SPAN approximation).
3. **Statutory Cost Deduction:** Call `calculate_fno_charges()` per leg (Brokerage, STT, NSE Txn, SEBI, Stamp Duty, 18% GST) plus configurable bid-ask slippage.
4. **Rollover & Expiry Settlement:** Intrinsic-value cash settlement on expiry day; configurable DTE rollover rule.
5. **Data Requirements:** Requires historical NFO option-chain OHLC/OI bars supplied by user/licensed broker feed (never fabricated).

## Planned Acceptance Tests
- Deterministic 2-year NIFTY Short Strangle regression fixture
- Hedge-benefit margin comparison vs unhedged margin
- Expiry-shift holiday test (e.g. Thursday holiday → Wednesday expiry)
- Zero look-ahead bias verification
