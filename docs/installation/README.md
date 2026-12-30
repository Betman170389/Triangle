# Installation & Setup Guide

TRIANGLE is a **local-first** application designed to run directly on your own computer. No cloud deployment, paid hosting, or telemetry account is required.

> **Verification Status Notice:**
> - **Linux (Ubuntu 24.04):** Verified on the frozen RC (`rc-private-beta-v1` @ `e24bd5e`).
> - **macOS:** Uses the same POSIX `scripts/start_triangle.sh` flow; not separately tested on macOS hardware in this environment.
> - **Windows 11 (`scripts/start_triangle.ps1`):** Script hardened with `npm ci` check and documented below, **NOT YET verified on a native Windows 11 machine**. Please report Windows 11 findings using [`guides/private-beta-feedback-template.md`](../../guides/private-beta-feedback-template.md).

---

## 1. System Requirements

| Component | Minimum | Recommended |
| :--- | :--- | :--- |
| **OS** | Windows 11 (64-bit), macOS 12+, or Ubuntu 22.04+ | Ubuntu 24.04 LTS / Windows 11 23H2+ / macOS 14+ |
| **RAM** | 8 GB | 16 GB |
| **Disk Space** | 2 GB free | 5 GB free (for venv, node_modules, local data) |
| **Network** | Required for initial dependency install & optional external feeds/LLM | Standard broadband |

## 2. Required Software

- **Git** (`git --version`)
- **Python 3.11 or 3.12** (`python3 --version` / `py --version`) with `venv` support
- **Node.js 20+ or 22+** with `npm` (`node --version && npm --version`)
- A modern Chromium/Firefox/Safari browser

---

## 3. Clone & Checkout the Frozen Release Candidate

```bash
git clone https://github.com/Betman170389/Triangle.git
cd Triangle
git checkout rc-private-beta-v1
```

> **Note:** `Betman170389/Triangle` is currently **PRIVATE**. You need approved GitHub collaborator access to clone it.

---

## 4. Platform Setup & Startup

### Linux / Ubuntu

```bash
# Ensure python3-venv is available on Ubuntu/Debian
sudo apt-get update && sudo apt-get install -y python3-venv

# Start the unified runtime (creates .venv, checks deps, starts backend + frontend)
bash scripts/start_triangle.sh
```

### macOS

```bash
# Ensure Python 3.11+ and Node 20+ are installed (e.g., via Homebrew)
# Start the unified runtime
bash scripts/start_triangle.sh
```

### Windows 11 (PowerShell)

```powershell
# Run from the repository root (no Administrator rights required)
powershell -ExecutionPolicy Bypass -File scripts\start_triangle.ps1
```

> **Manual Backend / Frontend Startup (All OSes — Advanced):**
>
> **Backend (POSIX):**
> ```bash
> python3 -m venv .venv
> .venv/bin/pip install -e agent
> PYTHONPATH=agent .venv/bin/python -m uvicorn api_server:app --host 127.0.0.1 --port 8899
> ```
>
> **Frontend (separate terminal):**
> ```bash
> cd frontend
> npm ci
> npm run dev -- --host 127.0.0.1 --port 5173
> ```

---

## 5. Browser Access

Once both services are running:

- **Main Application UI:** `http://127.0.0.1:5173`
- **India Desk:** `http://127.0.0.1:5173/india`
- **Options Lab:** `http://127.0.0.1:5173/options`
- **Paper Trading:** `http://127.0.0.1:5173/paper-trading`
- **AI Research Desk:** `http://127.0.0.1:5173/desk`
- **Settings:** `http://127.0.0.1:5173/settings`
- **Backend OpenAPI / Docs (local):** `http://127.0.0.1:8899/docs`

---

## 6. BYOK AI Provider Configuration (Optional)

TRIANGLE works without any AI API key for core India Desk, F&O Calculator, CSV/JSON Option Chain, and Paper Trading workflows.

To enable AI Research Desk / Copilot features:

1. Open **Settings** in the app (`http://127.0.0.1:5173/settings`) **or** copy the repository `.env.example` (if present) / create a local `.env` file (never commit `.env`).
2. Supply your own API key from your preferred provider (e.g., OpenRouter, OpenAI, or Anthropic).
3. Restart the backend if you edited `.env` manually.

> **API Cost Warning:** All AI requests are sent directly using **your own API key** and may incur usage charges from your chosen provider. Never share or commit API keys or broker credentials.

---

## 7. Shutdown & Restart

- **Shutdown:** Press `Ctrl+C` in the terminal running `scripts/start_triangle.sh` / `start_triangle.ps1` (or in each manual backend/frontend terminal).
- **Restart:** Re-run the same startup command. Local **SQLite WAL** paper-trading data (orders, positions, fills) persists across restarts.

---

## 8. Database Backup & Restore

Before testing upgrades or resetting your paper account, back up your local SQLite database inside `agent/data/` (or wherever your configured local DB resides — `agent/data/` is gitignored):

```bash
# Backup (run while backend is stopped for cleanest snapshot)
cp agent/data/*.db ~/triangle-paper-backup.db 2>/dev/null || true

# Restore
cp ~/triangle-paper-backup.db agent/data/
```

---

## 9. Troubleshooting (Quick Links)

- **Port `8899` or `5173` already in use:** Stop the existing process owning that port before restarting.
- **News widget shows offline:** Expected behavior when upstream news is unreachable — `/api/market/news` returns graceful offline state (`available: false`).
- **Option Chain shows `broker_not_configured`:** Expected when Dhan HQ v2 credentials are absent. Upload a local CSV/JSON snapshot instead.
- See the full [Troubleshooting Guide](../troubleshooting/README.md).

---

## 10. Uninstallation & Data Removal

1. Stop any running TRIANGLE backend/frontend processes.
2. Delete the cloned `Triangle` directory (which removes `.venv/`, `frontend/node_modules/`, and gitignored local `agent/data/` files).
3. Delete any manual `.env` or backup files you created outside the repo.
4. No system-wide registry entries, background daemons, or cloud records are left behind.
