# Triangle — Release Documentation & Deployment-Readiness Checklist (M3)

**Baseline Branch:** `feat/milestone-3-obsidian-india-platform`  
**Repository Visibility:** `PRIVATE` (`Betman170389/Triangle`)  
**Recommended Release Tier:** **Controlled Single-User Local Private Beta (`PAPER` Mode Default)**  
**Live-Money Status:** **NOT ENABLED / NOT CERTIFIED** (Zero live broker sandbox E2E tests executed)

---

## 1. Quick Start (Single-User Local Beta)

### Linux / macOS
```bash
./scripts/start_triangle.sh
```

### Windows 11 (PowerShell)
```powershell
.\scripts\start_triangle.ps1
```
> **Compatibility Notice:** `scripts/start_triangle.ps1` was authored on Linux and has **not** been tested on a native Windows 11 machine. Verify on Windows 11 before claiming native Windows support.

### Manual Verification Commands
```bash
# Backend regression suite
PYTHONPATH=agent .venv/bin/python -m pytest \
  agent/tests/test_india_*.py \
  agent/tests/test_triangle_*.py -q

# Frontend production build
cd frontend && npm run build
```

---

## 2. Environment Variables (Local-Only / BYOK)

| Variable | Default | Required | Notes |
|---|---|---|---|
| `TRIANGLE_API_HOST` | `127.0.0.1` | No | Keep loopback-only unless TLS & auth proxy configured |
| `TRIANGLE_API_PORT` | `8899` | No | Authoritative FastAPI port |
| `TRIANGLE_WEB_PORT` | `5173` | No | Vite dev server port |
| `TRIANGLE_RATE_LIMIT_PER_MIN` | `60` | No | Per-client sliding-window limit on `/api/triangle/*` |
| `TRIANGLE_PAPER_DB` | `agent/data/triangle_paper.db` | No | SQLite WAL ledger (gitignored) |
| `TRIANGLE_FNO_UNIVERSE_FILE` | *(unset)* | No | Optional CSV/JSON F&O lot-size override |
| `DHAN_CLIENT_ID`, `DHAN_ACCESS_TOKEN` | *(unset)* | No | Optional Dhan HQ v2 option-chain feed |
| `KITE_API_KEY`, `KITE_API_SECRET`, `KITE_ACCESS_TOKEN` | *(unset)* | No | Optional Zerodha Kite Connect adapter |
| `FYERS_APP_ID`, `FYERS_SECRET_KEY`, `FYERS_ACCESS_TOKEN` | *(unset)* | No | Optional Fyers API v3 adapter |
| `ANGEL_API_KEY`, `ANGEL_CLIENT_ID`, `ANGEL_TOTP_SECRET` | *(unset)* | No | Optional Angel One SmartAPI adapter |

---

## 3. Pre-Deployment Checklist (Controlled Private Beta)

- [x] Authoritative FastAPI server (`agent/api_server.py`) runs cleanly in reproducible `.venv`
- [x] Strict Pydantic `ConfigDict(extra="forbid")` on all Triangle financial & paper request models
- [x] CSRF / `Origin` / `Sec-Fetch-Site: cross-site` protections enforced (`HTTP 403`)
- [x] Default **₹5,00,000** `PaperIndiaBroker` safety cap enforced strictly on backend
- [x] SQLite WAL persistence & `client_order_id` idempotency verified
- [x] Option Chain honestly reports `BROKER NOT CONFIGURED` (`is_live: false`) without credentials
- [x] Uploaded CSV/JSON snapshots explicitly labeled `UPLOADED SNAPSHOT · NOT LIVE`
- [x] Zero hardcoded secrets committed; `agent/data/` ignored by Git
- [x] Obsidian (`#060608`) + Electric Orange (`#FF5A1F`) design system applied across app & website
- [ ] Run `scripts/start_triangle.ps1` on a native Windows 11 machine
- [ ] Configure TLS reverse proxy & managed auth before any remote/multi-user exposure
- [ ] Complete broker sandbox E2E testing & SEBI/legal compliance review before any live-money execution
- [ ] Decide when to flip `Betman170389/Triangle` from `private` to `public`

---

## 4. Explicit Safety & Compliance Disclosures
- Triangle is **research, simulation, and education software** — **not** SEBI-registered investment advice.
- All paper orders are **simulated** and never route to real exchanges.
- External market data feeds (e.g., Yahoo Finance, Dhan HQ v2) remain subject to the provider's licensing and terms of service.
