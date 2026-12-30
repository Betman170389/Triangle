# Development & Contributing Guide

This guide complements the root [`CONTRIBUTING.md`](../../CONTRIBUTING.md) with exact verification commands for the **TRIANGLE** unified runtime.

---

## 1. Local Contributor Workflow

1. **Fork** the repository (when access allows) or create a dedicated branch from the approved base commit.
2. **Create a feature/docs branch** (e.g., `fix/...`, `feat/...`, `docs/...`). Never commit directly to `main`.
3. **Make focused, minimal changes** that preserve existing upstream attribution (`LICENSE`, `NOTICE`).
4. **Run the quality gate** (below) before opening a Pull Request.
5. **Submit a Pull Request** using `.github/pull_request_template.md`, attaching actual test outputs and screenshots for UI changes.

---

## 2. Verification & Test Commands

### Backend Tests (`pytest`)
```bash
PYTHONPATH=agent .venv/bin/pytest agent/tests/ -q
```

### Frontend Unit Tests (`vitest`)
```bash
cd frontend
npx vitest run
```

### TypeScript Check & Production Build
```bash
cd frontend
npx tsc -b && npm run build
```

*(CI workflow reference: `.github/workflows/triangle-ci.yml`.)*

---

## 3. Code Quality Expectations

- **Backend safety:** Keep `extra="forbid"` on new Pydantic request models, validate Indian tickers strictly, and preserve the **₹5,00,000** default PAPER safety cap.
- **Honest data provenance:** Never fabricate prices, OI, PCR, Max Pain, or live statuses. Always distinguish uploaded snapshots from live feeds.
- **Design system:** Follow the **Obsidian Black (`#060608`) + Electric Orange (`#FF5A1F`)** tokens documented in [`assets/branding/README.md`](../../assets/branding/README.md).
- **Zero telemetry / zero secrets:** Never add tracking beacons or commit `.env`, API keys, or `agent/data/` files.
