# 04 — Backend & API Audit

## Backend Module Inventory
- **Host:** `agent/api_server.py` (FastAPI, `docs_url=None`, CORS configured via `_get_cors_origins()`)
- **API Route Modules:** 45 files under `agent/src/api/`
- **Auth Model:** Single shared API token via `require_auth` (`agent/src/api/security.py:559`) + single-use ~60s SSE tickets (`agent/src/api/auth_routes.py:47`)

## Triangle API Inventory (`agent/src/api/triangle_routes.py`)

| Endpoint | Method | Purpose | Auth | Status | Risks |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/api/triangle/defaults` | `GET` | India market/session/lot defaults | **NONE** | WORKING | Unauthenticated (low risk, static defaults) |
| `/api/triangle/symbol` | `GET` | Normalize NSE/BSE ticker/alias | **NONE** | WORKING | Unauthenticated; should enforce `require_auth` for parity |
| `/api/triangle/market-status` | `GET` | Live IST open/pre-open/closed status | **NONE** | WORKING | Unauthenticated; uses hardcoded 2025–2026 holidays |
| `/api/triangle/expiry` | `GET` | Holiday-adjusted monthly F&O expiry | **NONE** | WORKING | Unauthenticated; uses static weekday `3` (Thu) |
| `/api/triangle/fno-charges` | `POST` | Itemized NFO statutory charges | **NONE** | WORKING | No rate limiting; unauthenticated |
| `/api/triangle/margin` | `POST` | Approximate SPAN+Exposure margin | **NONE** | WORKING | Simplified 15% flat approximation, not broker SPAN |
| `/api/triangle/options-analytics` | `POST` | PCR, Max Pain, ATM straddle, S/R | **NONE** | WORKING | No upper bound on `rows` list size (DoS risk if unbounded) |
| `/api/triangle/brokers` | `GET` | Supported broker specs & env var names | **NONE** | WORKING | Reveals env var names (no secret values) |
| `/api/triangle/registry` | `GET` | India-filtered roles/templates/skills | **NONE** | WORKING | Unauthenticated |
| `/api/triangle/fno-universe` | `GET` | 72-symbol F&O lot-size universe | **NONE** | WORKING | Static table; not synced from NSE master |
| `/api/triangle/option-chain-feeds` | `GET` | Option-chain feed readiness specs | **NONE** | WORKING | Unauthenticated |

## Key Backend Findings
- **Finding `API-01` (MEDIUM):** `triangle_routes.py` does NOT include `dependencies=[Depends(require_auth)]`, unlike `market_routes.py:21` and `options_routes.py:305`.
- **Finding `API-02` (MEDIUM):** `POST /api/triangle/options-analytics` lacks `max_length` validation on `rows`.
- **Finding `API-03` (HIGH for SaaS):** No API rate limiting middleware observed in `triangle_routes.py`, no OpenAPI versioning strategy (`/v1/`), and no distributed job queue for long-running backtests.
