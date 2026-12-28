# 09 — Performance & Scalability Audit

## Load-Test Capacity Assessment

> **No load tests were executed against a deployed environment.** Per audit rules, capacity claims are strictly marked `NOT VERIFIED`.

| Concurrency Target | Readiness | Architectural Bottlenecks | Required Validation |
| :--- | :--- | :--- | :--- |
| **10 concurrent users** | **NOT VERIFIED** *(likely feasible for read-only `/api/triangle/*`)* | Single-process Uvicorn; SQLite write-locks on shared sessions/DBs; in-process backtests | k6/Locust test + WAL mode check |
| **100 concurrent users** | **NOT READY** | SQLite write contention, local filesystem state, no Redis cache, Yahoo Finance IP rate limiting | PostgreSQL + Redis + async job workers + licensed data feed |
| **1,000 concurrent users** | **NOT READY** | No horizontal scaling, no CDN/edge caching, no worker pool for LLM/backtest tasks | Kubernetes/ECS autoscaling + queue (Celery/Temporal) + DB pooler |
| **10,000 concurrent users** | **NOT READY** | No real-time WebSocket fan-out layer, no sharded time-series DB, no rate-limit tiering | Dedicated market-data fan-out service + TimescaleDB/ClickHouse + multi-region CDN |

## Key Performance Notes
- **Frontend:** Vite production build splits `vendor-react`, `vendor-series` (ECharts), and `vendor-renderer` (ZRender) cleanly (`frontend/vite.config.ts:60-66`).
- **Backend:** Upstream `agent/src/api/triangle_routes.py` uses pure-Python stdlib computations (sub-millisecond per request) — zero Pandas overhead.
- **External Bottleneck:** Yahoo Finance rate-limits by source IP (`yahoo_client.py:5`), which makes uncached multi-user polling unsustainable in production.
