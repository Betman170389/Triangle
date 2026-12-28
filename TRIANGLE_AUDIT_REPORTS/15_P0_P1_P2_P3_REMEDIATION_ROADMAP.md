# 15 — Prioritized Remediation Roadmap (P0 / P1 / P2 / P3)

## P0 — Launch Blockers (Must fix before ANY external/live user)

| ID | Severity | File / Component | Finding & Fix | Effort | Validation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P0-01** | CRITICAL | Whole app (`agent/src/api/security.py`, DB layer) | Add multi-user auth (OIDC/OAuth), RBAC, password hashing, PostgreSQL tenant isolation, and encrypted secret vault (stop writing secrets to `agent/.env`). | 3–6 wks | Two-user isolation E2E tests |
| **P0-02** | CRITICAL | `agent/src/brokers/live_adapters.py` | Complete full order lifecycle (`modify`, `cancel`, `order_book`, `positions`, `funds`, idempotency keys, OAuth token refresh) and run broker sandbox E2E tests. | 2–4 wks | Sandbox integration test suite |
| **P0-03** | CRITICAL | Market data layer (`registry.py`) | Replace Yahoo Finance for commercial/external users with a **licensed NSE/BSE/NFO data feed** (or broker-supplied user tokens). | 2–3 wks | Licensing sign-off + live feed test |
| **P0-04** | HIGH | Legal / Compliance | Obtain qualified counsel sign-off on SEBI RA/IA/algo rules, broker API SaaS ToS, and DPDP Act 2023 consent/privacy flows. | 2–4 wks | Signed compliance checklist |

## P1 — Must Fix Before Public Launch

| ID | Severity | File / Component | Finding & Fix | Effort | Validation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P1-01** | MEDIUM | `agent/src/api/triangle_routes.py` | Add `dependencies=[Depends(require_auth)]`, rate limiting, and `max_length` bounds on `options-analytics.rows`. | 1–2 days | `401` / `422` / `429` API tests |
| **P1-02** | HIGH | `agent/src/brokers/india_broker.py` | Persist `PaperIndiaBroker` state & immutable audit log to PostgreSQL/SQLite (currently in-memory only). | 2–3 days | Restart persistence test |
| **P1-03** | HIGH | Infra (`Dockerfile`, Cloud IaC) | Deploy managed PostgreSQL with automated backups, HTTPS/TLS reverse proxy, secrets manager, and Sentry + OpenTelemetry observability. | 1–2 wks | Staging smoke + restore drill |
| **P1-04** | HIGH | QA / CI | Run full `pytest` (`1,281` files) and `vitest` (`166` files) in CI, plus `pip-audit` and `npm audit`. | 2–4 days | Green CI run on `main` |

## P2 — Important Improvements

| ID | Severity | File / Component | Finding & Fix | Effort | Validation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P2-01** | MEDIUM | `agent/src/india_fno_universe.py`, `india_calendar.py` | Load full ~180–200+ NSE F&O stock lot sizes and annual holidays dynamically from exchange instrument master files. | 3–5 days | Daily sync job + diff test |
| **P2-02** | MEDIUM | `agent/backtest/engines/india_fno.py` | Implement `IndiaFNOEngine(BaseEngine)` for multi-leg historical NFO backtesting with true hedge-aware margin. | 2 wks | Multi-leg backtest fixtures |
| **P2-03** | MEDIUM | `frontend/src/pages/Desk.tsx`, `OptionsLab.tsx`, `IndiaDesk.tsx` | Wire Desk pickers to `/api/triangle/registry`, wire `OptionsLab` to Indian option chains, make `IndiaDesk` workflows click-to-launch, remove US copy. | 1 wk | Playwright E2E checks |
| **P2-04** | MEDIUM | `pyproject.toml`, `Dockerfile`, `docker-compose.yml` | Clean up upstream `vibe-trading` names, labels, and unused `VIBE_TW_STOCK_DB` volume; drop unused `SETUID`/`SETGID` caps. | 1 day | `docker compose config` + build |

## P3 — Future Enhancements

- Replace `pickle.loads` cache in `agent/src/tools/alpha_bench_tool.py:230` with Arrow/Parquet/JSON.
- Replace brittle `"Triangle" not in base_sys` check in `agent/src/agent/runtime.py:442` with an explicit marker flag.
- Add MCX Commodities engine & calendar support.
- Add WebSocket tick fan-out service & TimescaleDB/ClickHouse for 1,000–10,000+ concurrent users.
