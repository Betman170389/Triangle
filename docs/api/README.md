# API Reference

TRIANGLE runs a single authoritative FastAPI server (`agent/src/api_server.py`) bound to `127.0.0.1:8899` by default.

> **Interactive OpenAPI Schema:** When the backend is running locally, visit `http://127.0.0.1:8899/docs` for the live, auto-generated Swagger UI covering all 215+ mounted routes.

---

## Conventions & Guards

- **Strict validation:** Triangle request schemas use Pydantic `extra="forbid"` to reject unexpected fields with `HTTP 422`.
- **Indian symbol validation:** Market/news symbol parameters accept `.NS`, `.BO`, and `^(NSEI|NSEBANK|BSESN|INDIAVIX)` patterns. Disallowed formats return `HTTP 422`.
- **Origin / CSRF checks:** Same-origin protections remain enabled across mutating endpoints (`HTTP 403` on unauthorized cross-origin calls).
- **PAPER-only safety cap:** Paper order endpoints enforce the backend default **₹5,00,000** notional cap (`HTTP 400` / `422` when exceeded).
- **Zero fake live data:** Unavailable upstream data returns explicit provenance (`available: false` or `broker_not_configured`).

---

## Core `/api/triangle/*` Endpoints

| Group | Base Path / Pattern | Purpose | Safety / Provenance |
| :--- | :--- | :--- | :--- |
| **India Desk & Status** | `/api/triangle/*` | IST market status, monthly expiry, broker adapter configuration summary, F&O universe lookup (`TRIANGLE_FNO_UNIVERSE_FILE` override). | Read-only; reports actual configured state. |
| **F&O Charges & Margin** | `/api/triangle/*` | Computes brokerage, STT, exchange fees, GST, SEBI charges, stamp duty, and margin estimates. | `extra="forbid"`; informational estimate only. |
| **Option Chain** | `/api/triangle/option-chain/*` | Checks Dhan HQ v2 configuration (`/status`), accepts manual CSV/JSON snapshot uploads, returns strike data with source & freshness metadata. | Returns `broker_not_configured` when credentials are absent; uploaded snapshots never tagged live. |
| **Paper Trading** | `/api/triangle/paper/*` | Lists/places simulated `PAPER` orders, tracks positions & realized/unrealized P&L, supports confirmed reset. | **SQLite WAL** persistence; **₹5,00,000** backend cap; never places live broker orders. |

---

## Key Unified Platform Endpoints

| Endpoint | Method | Purpose | Status / Fallback |
| :--- | :--- | :--- | :--- |
| `/api/market/news` | `GET` | Fetches market news for validated symbols (e.g., `^NSEI`, `RELIANCE.NS`). | Returns `HTTP 200` with `available: false` and `articles: []` when offline. |
| `/api/personal-strategies` | `GET` / `POST` | Manages saved user strategy entries under same-origin auth rules. | Enforces origin/auth protections (`403` if invalid origin). |
| `/api/options/*` | `GET` / `POST` | Analytical payoff curves & Portfolio Greeks for Options Lab (`/options`). | Local computation; no fabricated live market quotes. |
| `/api/desk/*` & `/api/agent/*` | Various | Research Desk templates, run plans, session history, and BYOK agent execution. | Requires user BYOK LLM key for model calls. |

---

## HTTP Status Codes

| Code | Meaning |
| :--- | :--- |
| `200 OK` | Request succeeded (note: `/api/market/news` may still include `available: false` for graceful offline mode). |
| `400 Bad Request` | Business-rule rejection (e.g., paper safety limit exceeded, malformed CSV/JSON upload). |
| `403 Forbidden` | Origin / CSRF / authorization guard rejected the request. |
| `422 Unprocessable Entity` | Pydantic schema error (`extra="forbid"`), invalid Indian ticker regex, or missing required field. |
| `500 Internal Server Error` | Unexpected server exception — inspect backend terminal logs. |

---

## Further Reading

- Legacy upstream CLI & API reference preserved in [`guides/cli-and-api.md`](../../guides/cli-and-api.md).
- Interactive local schema: `http://127.0.0.1:8899/docs` (when backend is running).
