# 05 — Database & Data Integrity Audit

## Current Persistence Architecture
The repository does **not** use PostgreSQL, MySQL, MongoDB, or an ORM/migration framework (no Alembic). It relies on **multiple local SQLite databases and flat filesystem storage**:

| Store / File | Location / Evidence | Purpose |
| :--- | :--- | :--- |
| **Sessions Search DB** | `agent/src/session/search.py:153-169` | `sessions`, `messages` tables (`check_same_thread=False`) |
| **Projects Index DB** | `agent/src/projects/index.py:18-56` | `projects`, `ideas`, `notes`, `edges` (`check_same_thread=False, timeout=30`) |
| **Evidence Store DB** | `agent/src/projects/evidence_store.py:46,220` | `strategy_regime_evidence` |
| **Goals Store DB** | `agent/src/goal/store.py:118-232` | `goals`, `goal_claims`, `goal_criteria`, `goal_evidence`, `goal_audits` |
| **Automation & Inbox DBs** | `agent/src/scheduling/automation.py`, `inbox.py` | `tasks`, `runs`, `hosts`, `sources`, `tickets`, `policies`, `signals` |
| **Live Decision Budget DB** | `agent/src/live/runtime/decision_budget.py:67-76` | `settings`, `decisions`, `usage` |
| **Paper / Trade State** | `agent/src/paper/` & `PaperIndiaBroker` (in-memory) | Upstream uses disk-backed ledger; `PaperIndiaBroker` is **in-memory only** |

## Critical Data Integrity & Scalability Risks
- **Finding `DB-01` (CRITICAL for SaaS):** No multi-tenant schema (`user_id` / `tenant_id`), no row-level isolation, and no user account table.
- **Finding `DB-02` (HIGH):** SQLite write-lock contention under concurrent multi-user requests (`check_same_thread=False` is not a substitute for connection pooling or PostgreSQL).
- **Finding `DB-03` (HIGH):** `PaperIndiaBroker` (`agent/src/brokers/india_broker.py`) stores cash, positions, fills, and `audit_log` strictly **in memory** — process restart loses all simulated trading history.
- **Finding `DB-04` (MEDIUM):** Manual schema creation via `CREATE TABLE IF NOT EXISTS` (`evidence_store.py:189` explicitly notes it never alters existing tables); no Alembic/Flyway migrations, no automated point-in-time backups, no DR procedure.
