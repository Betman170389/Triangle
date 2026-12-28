# Triangle — India-Only Product Roadmap

This document tracks the transformation of the upstream MIT `HKUDS/Vibe-Trading` codebase into **Triangle**, an AI-native trading and research platform built **exclusively for Indian traders (NSE, BSE & NFO)**.

---

## Phase 1: Foundation & India-Only Scope (Current)
- [x] Professional GitHub profile (`Betman170389`) and Triangle repo metadata/topics
- [x] Clone `HKUDS/Vibe-Trading` (MIT) into private `Triangle` repo with full `LICENSE` and `NOTICE` preserved
- [x] Audit existing India support (`agent/backtest/engines/india_equity.py` already models T+1 delivery, circuit bands, and full Indian cost stack)
- [ ] Set default market/timezone to `India / NSE / BSE` and `Asia/Kolkata` (IST, `UTC+5:30`)
- [ ] Strip/hide non-India default universes (US / HK / China-A / Korea / Vietnam / Taiwan / Brazil / Argentina / Crypto) from user-facing defaults and prompts
- [ ] Default currency formatting to **INR (`₹`)** with Indian number grouping (`en-IN`: lakhs/crores)

## Phase 2: NSE / BSE Equities Excellence
- [ ] Default symbol normalization (`.NS` / `.BO`) so users can type `RELIANCE`, `TCS`, `INFY`, `HDFCBANK` without suffixes
- [ ] NSE/BSE market calendar & holiday list (blocking orders/bars on exchange holidays)
- [ ] Historical index membership snapshots for NIFTY 50, NIFTY Next 50, NIFTY Midcap 100, and Bank Nifty
- [ ] Update & verify statutory cost table (STT, stamp duty, NSE/BSE txn charges, SEBI fee, GST, DP charge) for both **Delivery (CNC)** and **Intraday (MIS)**
- [ ] Rebrand web UI (`frontend/`) title, logo, empty states, and example prompts for Triangle & Indian equities

## Phase 3: NFO Derivatives (NIFTY / BANKNIFTY / FINNIFTY / Stock F&O)
- [ ] Add `agent/backtest/engines/india_fno.py` supporting:
  - Contract lot sizes & expiry calendar (weekly/monthly expiries, holiday shift rules)
  - Separate F&O statutory cost stack (options vs futures STT, exchange txn charges, stamp duty)
  - SPAN + Exposure margin approximation
- [ ] Connect `agent/src/quantlib/options.py` and Options Lab UI to Indian indices (NIFTY / BANKNIFTY)
- [ ] Options chain analyzer & payoff builder with IST expiry countdown, PCR, max pain, and IV skew

## Phase 4: Indian Broker & Live Data Integrations
- [ ] Abstract broker adapter interface (`data` + `paper` + `live` with explicit confirmation gates & kill switch)
- [ ] Priority broker connectors (configurable via env/settings, credentials stored locally only):
  1. Zerodha Kite Connect
  2. Dhan HQ / Fyers / Angel One SmartAPI
- [ ] Live WebSocket tick/bar ingestion aligned to `09:15 – 15:30 IST`
- [ ] Immutable trade journal with reasoning trace, P&L breakdown after charges, and SEBI-compliant audit log
