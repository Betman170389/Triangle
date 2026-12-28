# 11 — Deployment & Production Infrastructure Audit

## Existing Infrastructure Files
- `Dockerfile` — **Strong baseline:** 3-stage build (`node:22-slim` + `python:3.11-slim`, pinned by SHA256 digest), `--require-hashes` on `requirements-lock.txt` and `requirements-channels-lock.txt`, no `build-essential` in runtime image, WeasyPrint libs & fonts included.
- `docker-compose.yml` — **Strong container hardening:** `read_only: true`, `cap_drop: ALL`, `no-new-privileges:true`, `mem_limit: 4g`, `cpus: 2`, `pids_limit: 512`, `restart: unless-stopped`, bound to `127.0.0.1:8899`.
- `.github/workflows/` — 6 workflows: `test.yml`, `docker-build.yml`, `desktop-windows.yml`, `loader-health.yml`, `wiki.yml`, `wiki-deploy.yml`.
- **Public Marketing Site:** Deployed via GitHub Pages at `https://betman170389.github.io/triangle-website/` (`HTTP/2 200`, `https_enforced: true`).

## Deployment Findings
- **Finding `OPS-01` (HIGH):** No cloud IaC (Terraform/Helm/Kubernetes/Cloud Run), no reverse proxy / TLS termination config for multi-user hosting, and no automated production DB backup/restore pipeline.
- **Finding `OPS-02` (HIGH):** No centralized observability stack (Sentry error tracking, structured JSON log shipping, OpenTelemetry tracing, Prometheus/Grafana metrics, uptime alerting).
- **Finding `OPS-03` (MEDIUM):** Branding/config leftovers from upstream:
  - `pyproject.toml:2` → `name = "vibe-trading-ai"`
  - `Dockerfile:62-66` → labels reference `Vibe-Trading` & `HKUDS/Vibe-Trading`
  - `docker-compose.yml:2,7,35` → service `vibe-trading` & Taiwan stock DB volume (`VIBE_TW_STOCK_DB`)
- **Finding `OPS-04` (MEDIUM):** No `CI` check-run visibility via the current GitHub App token (`Resource not accessible by integration` on `statusCheckRollup`), so CI pass/fail status on `Betman170389/Triangle` must be verified directly in the GitHub Actions tab.
- **Finding `OPS-05` (LOW):** No dedicated `/healthz` & `/readyz` checks wired to Triangle's India calendar/broker status in `triangle_routes.py`.
