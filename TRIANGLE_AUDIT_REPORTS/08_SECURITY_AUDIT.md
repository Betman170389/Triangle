# 08 — Security Audit

> **Safety Note:** No secret values, API keys, tokens, or broker credentials are included in this report.

## Static & Code Pattern Checks Executed
- High-confidence secret regex scan (`AKIA...`, `sk-...`, `ghp_...`, `AIza...`) across `agent/src/` and `frontend/src/`: **0 matches found.**
- Unsafe pattern scan (`verify=False`, `pickle.loads?`, `yaml.load(`, `shell=True`, `subprocess.*`) across all Triangle-added files (`india_*.py`, `brokers/`, `triangle_routes.py`, `india_*.py`): **CLEAN (0 matches).**

## Security Findings Register

| ID | Severity | Location | Finding | Remediation |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | **CRITICAL** *(for SaaS)* | Whole app (`agent/src/api/security.py`, `agent/.env`) | Single shared API token model; no user auth, password hashing, RBAC, or per-user tenant isolation. Web UI writes secrets directly to `agent/.env`. | Add OAuth/OIDC + RBAC + PostgreSQL tenant isolation + KMS/Vault encrypted secrets before onboarding external users. |
| **SEC-02** | **MEDIUM** | `agent/src/api/triangle_routes.py` | `/api/triangle/*` router lacks `dependencies=[Depends(require_auth)]`, unlike `market_routes.py:21` and `options_routes.py:305`. | Add `dependencies=[Depends(require_auth)]` (or explicitly classify public read-only endpoints). |
| **SEC-03** | **MEDIUM** | `agent/src/tools/alpha_bench_tool.py:230` | Uses `pickle.loads(blob)` (HMAC-authenticated before load, but relies on `API_AUTH_KEY` being set). | Replace pickle cache with JSON/Parquet/Arrow serialization. |
| **SEC-04** | **MEDIUM** | `agent/src/paper/matching/strategy_process.py:34,52` | Uses `pickle.load()` over IPC pipe between parent and strategy subprocess. | Ensure strict message validation / consider JSON or msgpack IPC. |
| **SEC-05** | **MEDIUM** | `agent/src/api/triangle_routes.py:169` | `POST /api/triangle/options-analytics` has no upper bound on `rows` length and no rate limiting. | Add Pydantic `max_length` (e.g., `500`) and rate-limit middleware. |
| **SEC-06** | **LOW** | `agent/src/api/triangle_routes.py:184` | `/api/triangle/brokers` exposes required env var names (no values). | Gate behind `require_auth` along with SEC-02. |
| **SEC-07** | **INFORMATIONAL** | `Dockerfile` / `docker-compose.yml` | Container runs as non-root `vibe`, so `cap_add: [SETUID, SETGID]` has no effect (noted in `docker-compose.yml:40-44`). Landlock handles confinement. | Remove unused `SETUID`/`SETGID` caps or document runtime confinement clearly. |

## Not Verified
- Full `pip-audit` / `npm audit` CVE scan (`NPM_CONFIG_AUDIT=false` in CI due to upstream 503 noted in `.github/workflows/test.yml`).
- Dynamic penetration testing (XSS, CSRF, SSRF, auth bypass) against the full running `api_server.py`.
