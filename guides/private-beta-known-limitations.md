# TRIANGLE Private Beta — Known Limitations

This document transparently lists current limitations for the **Post-M3D Private Beta**.

1. **Simulated `PAPER` Mode Only:** Live-money execution is disabled. Broker adapters (`Zerodha`, `Dhan`, `Fyers`, `Angel One`) are not sandbox-certified and currently support `LIMIT` orders only.
2. **Option Chain Data:** Without user-supplied Dhan HQ v2 credentials, `/india` displays **`BROKER NOT CONFIGURED`**. You may upload CSV/JSON snapshots, which are always labeled **`UPLOADED SNAPSHOT · NOT LIVE`**.
3. **Native Windows 11 Script Unverified:** `scripts/start_triangle.ps1` was authored on Linux and has **not** yet been verified on a native Windows 11 machine. Report any PowerShell execution-policy, path, or Ctrl+C cleanup issues.
4. **Offline Market News:** External market news feeds may be unavailable in restricted/offline networks. Triangle returns an honest empty state (`available: false`) with zero fabricated headlines.
5. **Default F&O Universe (72 Symbols):** Covers 5 indices + 67 liquid stocks out of the box. Override or extend via `TRIANGLE_FNO_UNIVERSE_FILE` (CSV or JSON).
6. **Hardcoded Reference Holiday Calendar (2025–2026):** Always verify current NSE/BSE exchange holidays and revised lot sizes against official circulars.
7. **Single-User Local Architecture:** Triangle runs locally on `127.0.0.1` with SQLite WAL storage — it is **not** a multi-user cloud SaaS.
8. **Future Multi-Leg Backtester:** `IndiaFNOEngine(BaseEngine)` is documented in [`guides/india-fno-engine-spec.md`](india-fno-engine-spec.md) for Milestone 4 (not implemented yet).
9. **Upstream Test Fixtures:** A few upstream Vitest fixtures (e.g., `MarketPulse.test.tsx`) still reference upstream global tickers and are scheduled for cleanup in Milestone 4.
10. **Not Investment Advice:** Triangle is research and educational software, **not** SEBI-registered investment advice.
