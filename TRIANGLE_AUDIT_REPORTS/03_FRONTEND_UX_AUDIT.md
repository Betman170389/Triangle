# 03 — Frontend & UI/UX Audit

## Inventory Summary
- **Framework:** React 19, TypeScript 5.7, Vite 8, Tailwind CSS 3.4, ECharts 6, Zustand 5, React Router 8, i18next (11 locales)
- **Pages:** 26 page components under `frontend/src/pages/`
- **Automated Tests:** 166 test files under `frontend/src/`

## Screen-by-Screen Audit (Key Screens)

| Screen / Route | Status | Evidence & Notes |
| :--- | :--- | :--- |
| **India Desk (`/india`)** | **PARTIALLY WORKING** | Live browser verified (`India Desk · Triangle`): live IST clock, `Live API` badge, monthly expiry (`2026-12-31`), backend F&O charges & margin (`via FastAPI`), broker readiness list. **Gaps:** symbol resolver still runs locally instead of calling `/api/triangle/symbol`; starter workflows are display-only (not click-to-launch into `/agent`). |
| **Sidebar / Navigation / Layout** | **WORKING** | Rebranded to **Triangle** (`BrandMark`, `SidebarNavigation`, `Layout`, `en.json` + 10 locales synced). Vitest `Layout.test.tsx` (18/18) and `Navigation.test.tsx` (8/8) passed. |
| **Agent Chat (`/`, `/agent`)** | **NOT VERIFIED** | Full UI exists; requires LLM API key and full `agent/api_server.py` backend running (not lightweight Triangle router). |
| **Desk / Multi-Agent (`/desk`)** | **NOT VERIFIED** | Full UI exists; not yet filtered to `GET /api/triangle/registry` India-only roles/templates. |
| **Options Lab (`/options`)** | **PARTIALLY WORKING** | Upstream UI targets US option chains (`en.json:833` explicitly reads *"browse US option chains"*); not yet wired to `/api/triangle/options-analytics` or live Indian feeds. |
| **Paper Trading (`/paper-trading`)** | **NOT VERIFIED** | Upstream paper UI exists; requires full backend runtime. |
| **Portfolio / Reports / Alpha Zoo / Research Lab** | **NOT VERIFIED** | Inherited upstream pages; compile cleanly under `tsc -b && vite build`, not runtime-tested with live Indian datasets in this audit. |

## Accessibility, Build & Console Notes
- `npm run build` (`tsc -b && vite build`): **PASSED** (exit code `0`).
- Strict i18n schema parity across all 11 locale JSON files verified by `tsc -b`.
- Known minor issue when running lightweight Triangle-only server: global top banner displays `Cannot load conversations.` because `/sessions` returns `404` without the full `api_server.py` host.
- **Missing for Production:** Dedicated user login/signup/profile screens, live broker OAuth connect modal, Triangle-branded empty states across inherited pages, and removal of US-centric copy (`US option chains`, etc.).
