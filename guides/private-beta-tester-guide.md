# TRIANGLE — Private Beta Tester Guide (Windows 11 · Local-First PAPER Mode)

Welcome to the **TRIANGLE Private Beta** (controlled cohort: 5–10 trusted Indian traders).

> [!IMPORTANT]
> **PAPER MODE ONLY:** Triangle runs exclusively in simulated **`PAPER`** mode by default with a backend-enforced **₹5,00,000** maximum order value cap. Do **not** connect live-money broker credentials during this beta.

---

## 1. Prerequisites
- Windows 11 (64-bit) — *no Administrator privileges required*
- **Python 3.12+** (check *"Add python.exe to PATH"* during install)
- **Node.js 20+ LTS** (includes `npm`)
- **Git for Windows**
- Optional: Your own OpenAI / Anthropic / Gemini API key (BYOK) for AI Copilot prompts

## 2. First-Time Setup & Launch
1. Open **Windows Terminal** (PowerShell, non-admin).
2. Clone or navigate to your Triangle folder:
   ```powershell
   cd C:\path\to\Triangle
   ```
3. Run the unified launcher:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\start_triangle.ps1
   ```
4. The script creates `.venv`, installs dependencies, starts FastAPI (`http://127.0.0.1:8899`), and launches the Vite UI (`http://127.0.0.1:5173`).
5. Open **`http://127.0.0.1:5173/india`** in Chrome or Edge.

## 3. Beta Participant Test-Case Checklist

Mark each item **PASS / FAIL / PARTIAL** in your feedback report:

- [ ] **TC-01 — Fresh Launch:** `scripts/start_triangle.ps1` completes without admin prompt; `http://127.0.0.1:8899/api/triangle/healthz` returns `{"status":"ok",...}`.
- [ ] **TC-02 — Default Theme & IST Clock:** `/india` opens in Obsidian Dark with live IST time and `Live API` green badge.
- [ ] **TC-03 — Market Pulse (`/`):** Shows `NIFTY 50`, `BANK NIFTY`, and `SENSEX` (no China/US default indices); offline news shows calm unavailable state (no fake headlines).
- [ ] **TC-04 — Symbol Resolver:** `HDFCBANK` → `HDFCBANK.NS`; `!!!@@@` shows inline validation error (never `!!!@@@.NS`).
- [ ] **TC-05 — F&O Calculator:** Valid `OPT SELL 120 × 75` shows `₹36.33` charges (`via FastAPI`); `-100` price or `0` lots shows inline error (never negative taxes or `-₹0.00`).
- [ ] **TC-06 — Option Chain Honesty:** Displays `BROKER NOT CONFIGURED` with zero fabricated prices. Uploading a `.csv`/`.json` snapshot computes PCR/Max Pain/OI chart tagged **`UPLOADED SNAPSHOT · NOT LIVE`**.
- [ ] **TC-07 — PAPER Order & Safety Cap:** During `09:15–15:30 IST`, placing `RELIANCE.NS 10 × ₹2,500` fills in `PAPER` mode. Attempting an order > `₹5,00,000` is rejected by backend. Outside market hours, IST session guard blocks the order cleanly.
- [ ] **TC-08 — Restart & SQLite Persistence:** Press `Ctrl+C`, re-run `start_triangle.ps1`, and confirm your `PAPER` position and cash balance remain intact.
- [ ] **TC-09 — Reset Confirmation:** Clicking **Reset** opens a destructive `ConfirmDialog` requiring explicit confirmation.
- [ ] **TC-10 — Starter AI Workflows:** Clicking **Launch** navigates to `/` with the prompt pre-filled; **Copy** copies to clipboard with toast.
- [ ] **TC-11 — Options Lab, Desk, Paper Trading & Settings:** Navigate `/options`, `/desk`, `/paper-trading`, `/settings`, `/correlation` and note any visual glitches or console errors.
- [ ] **TC-12 — Mobile Width Check:** Narrow browser window to ~`390px` width and confirm zero horizontal overflow or clipped badges.

## 4. Backup & Restore Your Local Paper Ledger
```powershell
Copy-Item agent\data\triangle_paper.db agent\data\triangle_paper.backup.db
```
To restore, stop Triangle (`Ctrl+C`), copy `triangle_paper.backup.db` back over `triangle_paper.db`, and restart.

## 5. How to Report a Bug
Use [`guides/private-beta-feedback-template.md`](private-beta-feedback-template.md) and attach:
1. Exact steps to reproduce
2. Screenshot (crop or blur any personal API keys!)
3. Browser DevTools console output
4. Terminal output from `start_triangle.ps1`
