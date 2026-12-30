# TRIANGLE — Private Beta User Onboarding & Operations Guide

**Release Tier:** Single-User, Local-First Private Beta (`PAPER` Mode Default)  
**Repository:** `Betman170389/Triangle` (**PRIVATE**)  
**Safety Guarantee:** Simulated `PAPER` trading with backend-enforced **₹5,00,000** max order cap. Zero live-money execution.

---

## 1. Prerequisites
- **Python 3.12+**
- **Node.js 20+** and `npm`
- **Git**
- Optional: your own LLM API key (OpenAI / Anthropic / Gemini) for BYOK AI Copilot workflows

## 2. One-Command Local Startup

### Linux / macOS
```bash
./scripts/start_triangle.sh
```

### Windows 11 (PowerShell)
```powershell
.\scripts\start_triangle.ps1
```
> **Note:** `scripts/start_triangle.ps1` was authored on Linux. Run it on your native Windows 11 machine and report any PowerShell execution-policy or path issues.

Open in browser:
- **India Desk:** `http://127.0.0.1:5173/india`
- **AI Copilot:** `http://127.0.0.1:5173/`
- **Health Check:** `http://127.0.0.1:8899/api/triangle/healthz`

## 3. Environment & BYOK Configuration
Set variables in your local shell or `agent/.env` (never commit secrets):
- `TRIANGLE_API_PORT=8899` · `TRIANGLE_WEB_PORT=5173`
- `TRIANGLE_RATE_LIMIT_PER_MIN=60`
- `TRIANGLE_PAPER_DB=agent/data/triangle_paper.db`
- `TRIANGLE_FNO_UNIVERSE_FILE=/path/to/nse_fno.csv` (optional CSV/JSON lot-size override)
- **BYOK LLM keys:** configured locally via **Settings → LLM Settings**
- **Optional Dhan HQ v2 option chain:** `DHAN_CLIENT_ID`, `DHAN_ACCESS_TOKEN` (without them, Option Chain honestly shows **Broker Not Configured** and supports CSV/JSON snapshot upload labeled **Uploaded Snapshot · Not Live**)

## 4. Paper Trading Safety & SQLite Backup
- Default simulated cash: **₹10,00,000**
- Default max order value cap: **₹5,00,000** (enforced in `PaperIndiaBroker`)
- Persistence file: `agent/data/triangle_paper.db` (SQLite WAL mode, gitignored)

### Backup
```bash
cp agent/data/triangle_paper.db agent/data/triangle_paper.backup.$(date +%Y%m%d).db
```

### Restore
1. Stop Triangle (`Ctrl+C`).
2. Replace `agent/data/triangle_paper.db` with your backup copy.
3. Restart via `./scripts/start_triangle.sh`.

## 5. Health Checks & Troubleshooting
- **Backend health:** `curl http://127.0.0.1:8899/api/triangle/healthz` → expect `{"status":"ok",...}`
- **Port conflict (`8899` already in use):** Stop the existing Triangle server or set `TRIANGLE_API_PORT=8900`.
- **Offline news:** When external news feeds are unreachable, `/api/market/news` returns `available: false` cleanly with zero fabricated headlines.
- **Recovery:** If a local `PAPER` state needs clearing, use **Reset** inside `Paper Order Ticket & Blotter` (protected by a destructive `ConfirmDialog`).
