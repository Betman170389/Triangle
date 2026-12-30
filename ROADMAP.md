# Roadmap

This roadmap reflects **verified implementation status** only. Future milestones carry **no promised release dates**.

## Completed
- **Milestone 1 (`68628ef`)** — Trust & Validation Hotfix (strict input validation, `extra="forbid"`, `-₹0.00` guard, regression tests)
- **Milestone 2 (`678a93a`)** — Unified Runtime & India Localization (`agent/api_server.py`, reproducible `.venv`, launcher scripts)
- **Milestone 2.1 (`323b831`)** — Stabilization & Verification (Indian news regex, broker test cap fixture, `python-pptx`, 11 synced locales)
- **Milestone 3A (`429b1db`)** — Obsidian Black (`#060608`) & Electric Orange (`#FF5A1F`) design foundation & ECharts theme
- **Milestone 3B (`66b72ed`)** — SQLite WAL `PAPER` trading API/ticket, honest Option Chain panel & workflow launch
- **Milestone 3C (`f6f5655`)** — Dynamic F&O universe CSV/JSON hook, lazy `echarts` (`-78.1%` gzip), `ConfirmDialog` reset
- **Milestone 3D (`3578653`)** — Release readiness checklist & website redesign
- **Private Beta RC (`rc-private-beta-v1` @ `e24bd5e`)** — Frozen release candidate, Indian Market Pulse indices, graceful offline news, CI workflow, beta guides

## Current Focus
- **Controlled Private Beta (5–10 invited Indian traders)** — local-first `PAPER` mode only
- **Native Windows 11 Verification** — validating `scripts/start_triangle.ps1` (`TC-01`–`TC-12`) on genuine Windows 11 hardware
- **Trader Feedback & Defect Triage** — P0–P3 classification via [`guides/private-beta-feedback-template.md`](guides/private-beta-feedback-template.md)

## Future (Planned — Not Yet Implemented)
- **Milestone 4 — India-Focused Quantitative Backtesting Engine:** Multi-leg `IndiaFNOEngine(BaseEngine)` with expiry rollover, slippage, and hedge-aware margin (design spec: [`guides/india-fno-engine-spec.md`](guides/india-fno-engine-spec.md))
- **Milestone 5 — Advanced Broker Integration & Security Hardening:** Sandbox-certified full order lifecycle, OAuth token refresh UI, order types beyond `LIMIT`, and hard daily-loss kill switch
- **Milestone 6 — Broader Beta & Release Readiness:** Full upstream CI green run, comprehensive Windows/macOS/Linux QA, and founder decision on repository visibility & licensing
