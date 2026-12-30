# Changelog

All notable changes to **TRIANGLE** are documented here. Commit hashes reference the verified repository history.

## Unreleased — Global FinTech Repository Transformation
- Added original TRIANGLE brand identity kit (`assets/branding/`), including `1280 × 640` GitHub social preview.
- Rebuilt root `README.md` for an international FinTech & developer audience.
- Added structured `docs/` documentation (installation, architecture with 5 Mermaid diagrams, features, API, security, use cases, troubleshooting).
- Added `SUPPORT.md`, `CHANGELOG.md`, `ROADMAP.md`, and `GOVERNANCE.md`.

## `rc-private-beta-v1` (`e24bd5e`) — Controlled Private Beta Release Candidate
- **Beta Readiness (`e24bd5e`):** Fixed exact `home.csi300` (`NIFTY 50`) and `home.sp500` (`SENSEX`) Market Pulse labels, added `npm ci` guard in `scripts/start_triangle.ps1`, added tester guide, feedback template, and known limitations.
- **RC Prep (`156842f`):** Indian Market Pulse indices (`^NSEI`, `^NSEBANK`, `^BSESN`), graceful offline `/api/market/news` (`HTTP 200`, `available: false`), `.github/workflows/triangle-ci.yml`, `guides/india-fno-engine-spec.md`, `guides/private-beta-onboarding.md`.

## Milestone 3 — Obsidian Terminal & Core India Workflows (`429b1db` → `3578653`)
- **M3D (`3578653`):** Release readiness checklist (`guides/release-readiness-m3.md`).
- **M3C (`f6f5655`):** Dynamic CSV/JSON F&O universe override hook (`TRIANGLE_FNO_UNIVERSE_FILE`), lazy dynamic `import("echarts")` (`IndiaDesk` gzipped chunk `-78.1%`), destructive `ConfirmDialog` for paper reset, `agent/data/` gitignored.
- **M3B (`66b72ed`):** SQLite WAL `/api/triangle/paper/*` endpoints (₹5,00,000 backend cap preserved), honest `GET /api/triangle/option-chain/status`, `PaperTradingPanel`, `OptionChainPanel` (CSV/JSON upload, never disguised as live), workflow `Launch` + `Copy`, permanent Obsidian Dark default.
- **M3A (`429b1db`):** Obsidian Black (`#060608`) & Electric Orange (`#FF5A1F`) design system, `echartsTriangleTheme.ts`, compact 4-tile KPI ribbon on `/india`.

## Milestone 2 & 2.1 — Unified Runtime & India Localization (`678a93a`, `323b831`)
- Unified authoritative FastAPI server (`agent/api_server.py`, 215 routes) inside reproducible `.venv`.
- Added `scripts/start_triangle.sh` & `scripts/start_triangle.ps1`.
- Allowed `.NS`/`.BO`/`^NSEI`/`^NSEBANK`/`^BSESN`/`^INDIAVIX` in `/api/market/news`.
- Synced India-first defaults across `en.json` and 10 non-English locales.
- Fixed `test_paper_fno_charges_deducted` fixture while keeping default ₹5,00,000 safety cap.

## Milestone 1 — Trust & Validation Hotfix (`68628ef`)
- Added `ConfigDict(extra="forbid")` to Triangle financial & options Pydantic models.
- Added strict Indian ticker validation and `-₹0.00` guard in `frontend/src/lib/india.ts`.
- Blocked negative/zero F&O calculator inputs with inline `role="alert"` errors.
- Added unit/regression tests (`test_triangle_routes_validation.py`, `india.test.ts`, `IndiaDesk.test.tsx`).
