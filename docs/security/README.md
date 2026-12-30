# Security & Trading Safety Architecture

TRIANGLE is engineered as a **single-user, local-first** application. Security and financial safety defaults are enforced in the backend — never purely in the UI.

To report a security vulnerability, follow [`SECURITY.md`](../../SECURITY.md).

---

## 1. Local-First & Zero Telemetry Posture

- Both backend (`127.0.0.1:8899`) and frontend (`127.0.0.1:5173`) bind to **loopback (`127.0.0.1`)** by default, not `0.0.0.0`.
- TRIANGLE contains **no analytics beacons, telemetry, usage tracking, or centralized user-data collection**.
- All paper-trading ledgers, session histories, and uploaded option-chain snapshots stay on your local disk (`agent/data/` is gitignored).

---

## 2. PAPER Trading Safety Controls

- **PAPER mode is the default** across the backend and UI.
- **No live broker order placement** is enabled in `rc-private-beta-v1`.
- **₹5,00,000 default safety cap:** The backend rejects simulated orders exceeding the configured single-order notional limit.
- **Visible labeling:** Simulated orders, blotter entries, and KPI badges explicitly indicate `PAPER MODE`.
- **Confirmed resets:** Resetting the PAPER account requires an explicit `ConfirmDialog` action and affects only local paper tables.

---

## 3. Bring Your Own Key (BYOK) Hygiene

- No API keys, tokens, or broker credentials are committed to the repository.
- User keys live only in local `.env` / runtime settings (gitignored).
- Never paste API keys into GitHub Issues, Pull Requests, or beta feedback templates.
- Avoid entering live broker trading credentials unless specifically configuring a documented, **non-trading read-only** data integration.

---

## 4. Input Validation & Origin Protections

- **Strict Pydantic schemas (`extra="forbid"`)** reject unexpected JSON keys (`HTTP 422`).
- **Indian ticker regex validation** restricts symbol parameters to expected NSE/BSE/index formats.
- **CSRF / Origin protections** remain enforced for mutating same-origin browser workflows.
- **Honest data provenance:** Option-chain endpoints explicitly report `broker_not_configured` when credentials are missing and never represent uploaded CSV/JSON snapshots as live feeds.

---

## 5. Known Security Scope Limitations

- TRIANGLE (`rc-private-beta-v1`) is **NOT** hardened for public multi-user SaaS deployment, reverse-proxy internet exposure, or live-money execution.
- Do **not** expose ports `8899` or `5173` directly to the public internet.
- SQLite database files are stored unencrypted on your local disk; protect your OS account and disk encryption (BitLocker / FileVault / LUKS) accordingly.
