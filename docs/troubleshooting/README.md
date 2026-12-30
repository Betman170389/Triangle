# Troubleshooting Guide

Common issues and verified solutions for running TRIANGLE locally.

---

## 1. Port `8899` or `5173` Is Already in Use
- **Symptom:** Backend or Vite fails to bind with `Address already in use`.
- **Fix:** Identify the process listening on that port before stopping it (do **not** terminate unrelated apps). On Linux/macOS:
  ```bash
  lsof -i :8899
  lsof -i :5173
  ```
  On Windows PowerShell:
  ```powershell
  Get-NetTCPConnection -LocalPort 8899,5173 -ErrorAction SilentlyContinue
  ```

## 2. Option Chain Displays `broker_not_configured`
- **Cause:** Optional Dhan HQ v2 read-only credentials are not configured.
- **Fix:** This is **expected behavior** (TRIANGLE never fabricates live option-chain data). Upload a local CSV/JSON snapshot via the Option Chain panel to analyze strikes offline.

## 3. Market News (`^NSEI`) Shows "No articles found."
- **Cause:** External news feed is unreachable, rate-limited, or blocked by your network.
- **Fix:** Expected graceful offline behavior (`/api/market/news` returns `HTTP 200` with `available: false`, `articles: []`). No action required.

## 4. `python3-venv` Missing on Ubuntu / Debian
- **Symptom:** `start_triangle.sh` fails creating `.venv`.
- **Fix:** Install the venv package and re-run:
  ```bash
  sudo apt-get update && sudo apt-get install -y python3-venv
  ```

## 5. Paper Order Rejected (Safety Cap)
- **Symptom:** Order returns `400` / `422` citing notional cap.
- **Cause:** The backend enforces a default **₹5,00,000** single-order safety cap for PAPER orders.
- **Fix:** Reduce order quantity or lot count so notional value stays within the limit.

## 6. Frontend Dependencies Missing on Windows 11
- **Symptom:** Vite fails to start after cloning.
- **Fix:** `scripts/start_triangle.ps1` runs `npm ci` automatically when `frontend\node_modules` is absent. If needed, run manually inside `frontend\`:
  ```powershell
  npm ci
  ```
- **Note:** Native Windows 11 execution has not yet been independently verified. Please attach exact PowerShell output when reporting an issue.

## 7. Need to Reset Corrupted Local Paper Data
1. Stop the backend cleanly (`Ctrl+C`).
2. Back up `agent/data/` first if you want to inspect historical orders.
3. Either use the **Reset PAPER Account** button inside `/india` (with confirmation dialog) or remove the local SQLite paper database file while stopped.
