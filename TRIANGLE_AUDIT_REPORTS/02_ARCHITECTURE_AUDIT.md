# 02 — Architecture Audit

## Current Architecture Diagram

```mermaid
flowchart TD
    USER["Single User Browser"]
    FE["React 19 + Vite SPA\n(frontend/src/)"]
    API["FastAPI Server\n(agent/api_server.py :8899)"]
    TRI["Triangle Router\n(/api/triangle/*)"]
    UP["Upstream Routers\n(/api/market, /options, /sessions, ...)"]
    AGENT["ReAct Agent & Desk\n(agent/src/agent, kernel, desk)"]
    BT["Backtest & Walk-Forward\n(agent/backtest, research_lab)"]
    PAPER["Paper / Shadow Ledger\n(agent/src/paper + PaperIndiaBroker)"]
    DB["Local SQLite + Filesystem\n(sessions.db, inbox.db, runs/, .env)"]
    EXT["External Services\n(Yahoo Finance, LLM APIs, Broker REST)"]

    USER --> FE
    FE --> API
    API --> TRI
    API --> UP
    UP --> AGENT
    UP --> BT
    UP --> PAPER
    AGENT --> DB
    BT --> DB
    PAPER --> DB
    BT --> EXT
    AGENT --> EXT
    TRI --> EXT
```

## Architectural Evaluation

- **Strengths:**
  - Clean modular separation between `backtest/`, `src/paper/`, `src/research_lab/`, `src/desk/`, `src/api/`, and `frontend/`.
  - Triangle's India-only modules are cohesive, well-typed, and zero-extra-dependency (stdlib-first).
  - Upstream Docker build uses hash-pinned lockfiles and a 3-stage minimal runtime image.
- **Fundamental Production Gap (Single-User vs Multi-Tenant SaaS):**
  - The repository is architected as a **single-user, self-hosted desktop/local tool**, NOT a multi-tenant web SaaS.
  - State lives in local SQLite files (`sessions.db`, `inbox.db`, `projects`, `goals`) and local directories (`agent/runs`, `agent/sessions`, `agent/uploads`, `agent/.env`).
  - Web UI settings mutate `agent/.env` directly (documented in `docker-compose.yml:27-30`).
- **Verdict:** Suitable for **local/self-hosted single-user research** today. **Not suitable** for public multi-user SaaS without introducing PostgreSQL, user identity/RBAC, per-tenant isolation, encrypted secret storage, and a proper job queue.
