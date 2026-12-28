# Triangle — Unified Runtime & Environment Setup

This guide documents Triangle's single authoritative FastAPI server (`agent/api_server.py`) and reproducible `.venv` setup.

## One-Command Startup

### Linux / macOS
```bash
./scripts/start_triangle.sh
```

### Windows 11 (PowerShell)
```powershell
.\scripts\start_triangle.ps1
```
> **Note:** `scripts/start_triangle.ps1` was authored on Linux and has **not** yet been verified on a native Windows 11 host. Run it on Windows 11 and report any path/policy issues.

Both scripts:
1. Create `.venv` automatically if missing and install `agent/requirements.txt`.
2. Check that `TRIANGLE_API_PORT` (default `8899`) is free without killing unrelated processes.
3. Start the **single authoritative FastAPI server** (`agent/api_server.py`), which mounts `/api/triangle/*` alongside `/sessions`, `/desk`, `/options`, `/paper`, `/settings`, `/channels`, `/portfolio`, `/alpha`, `/live`, and `/scheduled-runs`.
4. Start the Vite frontend dev server on `http://127.0.0.1:5173`.

## Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `TRIANGLE_API_HOST` | `127.0.0.1` | Bind host for FastAPI server |
| `TRIANGLE_API_PORT` | `8899` | Port for FastAPI server |
| `TRIANGLE_WEB_PORT` | `5173` | Port for Vite dev server |
| `TRIANGLE_RATE_LIMIT_PER_MIN` | `60` | Per-client sliding-window limit on `/api/triangle/*` |
| `KITE_API_KEY`, `KITE_API_SECRET`, `KITE_ACCESS_TOKEN` | *(unset)* | Optional Zerodha Kite Connect live adapter |
| `DHAN_CLIENT_ID`, `DHAN_ACCESS_TOKEN` | *(unset)* | Optional Dhan HQ v2 live adapter & option chain |
| `FYERS_APP_ID`, `FYERS_SECRET_KEY`, `FYERS_ACCESS_TOKEN` | *(unset)* | Optional Fyers API v3 live adapter |
| `ANGEL_API_KEY`, `ANGEL_CLIENT_ID`, `ANGEL_TOTP_SECRET` | *(unset)* | Optional Angel One SmartAPI live adapter |

## Security Boundaries
- CSRF / `Origin` / `Sec-Fetch-Site: cross-site` protections in `agent/src/api/security.py` remain strictly enforced.
- Paper trading (`PaperIndiaBroker`, SQLite WAL) is active by default — zero live orders are placed without explicit user credentials and opt-in.
- All secrets remain strictly local on the user's machine (BYOK).
