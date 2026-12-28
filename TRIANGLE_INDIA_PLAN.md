# Triangle — India-Only Product Roadmap

This document tracks the transformation of the upstream MIT `HKUDS/Vibe-Trading` codebase into **Triangle**, an AI-native trading and research platform built **exclusively for Indian traders (NSE, BSE & NFO)**.

---

## Phase 1: Foundation & India-Only Scope (Completed)
- [x] Professional GitHub profile (`Betman170389`) and Triangle repo metadata/topics
- [x] Clone `HKUDS/Vibe-Trading` (MIT) into private `Triangle` repo with full `LICENSE` and `NOTICE` preserved
- [x] Audit existing India support (`agent/backtest/engines/india_equity.py` already models T+1 delivery, circuit bands, and full Indian cost stack)
- [x] Add `agent/src/india_config.py` with India-only defaults (`india_equity`, `NSE`, `^NSEI`, `INR`/`₹`, `Asia/Kolkata`, `09:15–15:30 IST`)
- [x] Add Indian Rupee formatting (`₹` with `en-IN` lakh/crore grouping) in Python (`agent/src/india_config.py`) and TypeScript (`frontend/src/lib/india.ts`)
- [x] Add Triangle India defaults and local-only broker keys to `agent/.env.example`

## Phase 2: NSE / BSE Equities Excellence (Completed)
- [x] Add `normalize_indian_symbol()` helper (`.NS` / `.BO` & index aliases like `NIFTY 50`, `BANKNIFTY`, `SENSEX`) in backend & frontend
- [x] NSE/BSE market calendar & holiday list (`agent/src/india_calendar.py` with 2025–2026 holidays, IST session check, and holiday expiry shift)
- [x] Rebrand web UI (`frontend/`) title, Triangle SVG logo/favicon, `BrandMark`, sidebar, and document title to **Triangle**
- [x] Add Triangle India-exclusive system prompt & starter workflows (`agent/src/triangle_prompts.py`)

## Phase 3: NFO Derivatives (Completed)
- [x] Add `agent/backtest/engines/india_fno.py` supporting:
  - Configurable contract lot sizes & holiday-adjusted monthly expiry calendar
  - Separate F&O statutory cost stack (options vs futures STT, exchange txn charges, stamp duty, GST)
  - SPAN + Exposure margin approximation
- [x] Add `agent/src/india_options_analytics.py` computing PCR (OI & Volume), Max Pain, ATM straddle / implied move, Call/Put OI support & resistance, and IST trading-days countdown
- [x] Mount FastAPI endpoints under `/api/triangle/*` (`agent/src/api/triangle_routes.py` registered in `agent/api_server.py`)

## Phase 4: Indian Broker & Safety Rails (Completed)
- [x] Unified Indian broker interface & specs (`agent/src/brokers/india_broker.py`) for Zerodha Kite Connect, Dhan HQ, Fyers API v3, and Angel One SmartAPI
- [x] Safe `PaperIndiaBroker` default with kill switch, per-order INR value cap, IST market-hours guard, statutory charge deduction, and immutable audit log
- [x] Unit test suites for all 6 Triangle India modules (`test_india_config.py`, `test_india_calendar.py`, `test_india_fno.py`, `test_india_broker.py`, `test_india_options_analytics.py`, `test_triangle_prompts.py`)
