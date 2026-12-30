# TRIANGLE System Architecture

TRIANGLE is a **local-first, single-user, unified runtime** built around one authoritative FastAPI backend (`agent/src/api_server.py`) and one React 18 + Vite + Tailwind + ECharts frontend (`frontend/`).

It preserves the upstream modular AI agent and quantitative research architecture while adding dedicated **India-first modules** for NSE/BSE/NFO workflows, option-chain provenance, Indian statutory cost modeling, and a persistent **PAPER trading** ledger backed by SQLite WAL.

---

## 1. High-Level System Architecture

```mermaid
flowchart TB
    User["Indian Trader / Researcher (Browser)"]
    subgraph LocalMachine["User's Local Machine (Zero Telemetry)"]
        subgraph Frontend["Frontend (Vite / React 18 / Tailwind / ECharts)"]
            UI["Obsidian + Electric Orange Terminal UI"]
            Routes["Routes: /, /india, /options, /paper-trading, /desk, /settings"]
            Theme["useDarkMode + echartsTriangleTheme"]
        end

        subgraph Backend["Authoritative FastAPI Runtime (127.0.0.1:8899)"]
            App["api_server:app (215+ mounted routes)"]
            Guards["CSRF / Origin / Pydantic extra='forbid' Guards"]
            TriangleRouter["/api/triangle/* Router (India Desk, Paper, Option Chain, Calc)"]
            MarketRouter["/api/market/* Router (Indian Indices, Graceful News)"]
            AgentRouter["Agent, Session, Desk & Skill Routers"]
        end

        subgraph Storage["Local Persistence"]
            SQLite[("SQLite WAL Ledger\n(Paper Orders, Positions, Trades)")]
            Sessions[("Local Session & Workspace Files")]
            EnvFile[(".env (User BYOK Keys, Gitignored)")]
        end
    end

    subgraph External["Optional External Services (User-Initiated)"]
        LLM["BYOK LLM Providers\n(OpenRouter / OpenAI / Anthropic / etc.)"]
        YFinance["Market Data Feeds\n(e.g., yfinance — delayed/best-effort)"]
        Dhan["Dhan HQ v2 API\n(Optional Read-Only Option Chain)"]
        CSV["Local CSV / JSON Option Chain Snapshot"]
    end

    User --> UI
    UI --> Routes
    Routes --> Theme
    UI -->|"HTTP JSON / SSE (Same-Origin)"| Guards
    Guards --> App
    App --> TriangleRouter
    App --> MarketRouter
    App --> AgentRouter
    TriangleRouter --> SQLite
    AgentRouter --> Sessions
    App --> EnvFile
    AgentRouter -.->|"BYOK Only"| LLM
    MarketRouter -.->|"Graceful Offline Fallback"| YFinance
    TriangleRouter -.->|"Only If Credentials Configured"| Dhan
    User -.->|"Manual Upload"| CSV
    CSV -.-> TriangleRouter
```

---

## 2. Application Request Flow

Every mutating or read request passes through origin checks and strict Pydantic validation before reaching domain logic or local storage.

```mermaid
sequenceDiagram
    actor Trader
    participant SPA as React SPA (localhost:5173)
    participant API as FastAPI (127.0.0.1:8899)
    participant Val as Pydantic / Regex Guard
    participant Svc as Domain Service
    participant DB as SQLite WAL

    Trader->>SPA: Interacts with /india, /options, or /paper-trading
    SPA->>API: fetch("/api/triangle/...")
    API->>API: Validate Origin / CSRF policy
    API->>Val: Parse JSON (extra="forbid", ticker regex)
    alt Invalid Payload or Disallowed Field
        Val-->>SPA: HTTP 422 Unprocessable Entity
        SPA-->>Trader: Inline validation error message
    else Valid Payload
        Val->>Svc: Execute domain handler
        Svc->>DB: Transactional read / write (WAL mode)
        DB-->>Svc: Committed state
        Svc-->>API: Structured JSON (provenance + freshness)
        API-->>SPA: HTTP 200 OK
        SPA-->>Trader: Rendered terminal view + PAPER / Source badge
    end
```

---

## 3. Paper Order Lifecycle

All simulated orders are enforced strictly on the backend. There is **no live broker order placement path** in the frozen RC (`rc-private-beta-v1`).

```mermaid
stateDiagram-v2
    [*] --> Draft: User opens Paper Order Ticket
    Draft --> Validated: Strict Pydantic + symbol validation
    Validated --> Rejected: Exceeds ₹5,00,000 cap OR invalid input
    Validated --> Executed: Within ₹5,00,000 cap (PAPER only)
    Executed --> ChargesApplied: Deduct Indian F&O / equity charges
    ChargesApplied --> Persisted: Atomic commit to SQLite WAL
    Persisted --> OpenPosition: Update net qty, avg price, realized/unrealized P&L
    OpenPosition --> ClosedPosition: Opposing PAPER fill reconciles position
    OpenPosition --> ResetPending: User clicks "Reset PAPER Account"
    ResetPending --> [*]: ConfirmDialog approved → wipe paper tables only
    Rejected --> Draft: User adjusts quantity/price
```

---

## 4. AI Provider Integration (BYOK)

TRIANGLE never ships hardcoded provider keys. AI workflows are optional and operate strictly with credentials supplied locally by the user.

```mermaid
flowchart LR
    Trader["Trader configures key in Settings / .env"]
    Config["Local Environment / Runtime Config"]
    Router["Agent / Research Desk Router"]
    Skill["Selected Quantitative / Research Skill"]
    Guard["No Key Configured? → Honest Prompt"]
    Provider["External LLM API\n(User-Billed Provider)"]
    Output["AI Research Output\n(Local Session History)"]

    Trader --> Config
    Config --> Router
    Router --> Skill
    Router -->|"Key Missing"| Guard
    Router -->|"Key Present"| Provider
    Provider --> Output
```

> **Cost Notice:** AI API calls are billed directly by your chosen LLM provider under your own API key. TRIANGLE does not proxy, mark up, or log your keys.

---

## 5. Local Installation & Runtime Flow

```mermaid
flowchart TD
    Clone["git clone & checkout rc-private-beta-v1"]
    OS{"Operating System"}
    LinuxMac["bash scripts/start_triangle.sh"]
    Win["powershell -File scripts/start_triangle.ps1\n(Not yet verified on native Windows 11)"]
    Venv["Create/Reuse Triangle/.venv\nInstall Python dependencies"]
    Node["Check frontend/node_modules\nRun npm ci if missing & build/serve"]
    Port["Bind FastAPI api_server:app\non 127.0.0.1:8899"]
    Vite["Serve Vite Frontend\non 127.0.0.1:5173 (proxied /api)"]
    Browser["Open http://127.0.0.1:5173\nin local browser"]
    Stop["Ctrl+C stops foreground process;\nSQLite WAL persists locally"]

    Clone --> OS
    OS -->|"Linux / macOS"| LinuxMac
    OS -->|"Windows 11"| Win
    LinuxMac --> Venv
    Win --> Venv
    Venv --> Node
    Node --> Port
    Port --> Vite
    Vite --> Browser
    Browser --> Stop
```

---

## Architecture Boundaries & Invariants

| Boundary | Guarantee |
| :--- | :--- |
| **Single Authoritative Backend** | `api_server:app` inside `Triangle/.venv` mounts 215+ routes including `/api/triangle/*`, `/api/market/*`, and upstream agent routers. |
| **Strict Schema Validation** | Request models use `extra="forbid"` and explicit Indian ticker regex validation to prevent injection and malformed orders. |
| **Paper Safety Cap** | Backend enforces a default **₹5,00,000** single-order notional cap on all simulated PAPER orders. |
| **Data Provenance** | Option-chain endpoints explicitly report `broker_not_configured` when Dhan HQ v2 credentials are absent. Uploaded CSV/JSON snapshots are never labeled live. |
| **Graceful Offline Handling** | `/api/market/news` returns `HTTP 200` with `available: false` and `articles: []` when upstream news is unreachable. |
| **Zero Telemetry** | No analytics beacons, tracking pixels, or external reporting endpoints are included. |
| **Local SQLite WAL** | Paper orders, positions, and fills survive server restarts in a local SQLite database configured in Write-Ahead Logging (WAL) mode. |

---

## Key Code Locations

- Backend entrypoint: `agent/src/api_server.py` (invoked via `PYTHONPATH=agent .venv/bin/python -m uvicorn api_server:app`)
- India & Paper Trading backend modules: `agent/src/` (mounted under `/api/triangle/*`)
- Frontend entrypoint: `frontend/src/` (React 18, TypeScript, Tailwind CSS, ECharts)
- Startup scripts: `scripts/start_triangle.sh`, `scripts/start_triangle.ps1`
- CI workflow: `.github/workflows/triangle-ci.yml`
- Future M4 backtester design spec: [`guides/india-fno-engine-spec.md`](../../guides/india-fno-engine-spec.md) *(planned, not yet implemented)*
