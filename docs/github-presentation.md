# GitHub Presentation & Metadata Recommendations

This guide provides **ready-to-apply** GitHub repository presentation metadata for `Betman170389/Triangle`. No repository visibility, settings, or collaborator invitations are changed automatically.

---

## 1. Recommended Repository Description (GitHub "About" field)

> An India-first, local-first, AI-native quantitative research and paper trading platform (BYOK) for NSE/BSE/NFO workflows.

## 2. Recommended Topics / Tags

```text
india-stock-market
nse
bse
fno
options-trading
paper-trading
quantitative-research
algorithmic-trading
ai-agents
byok
local-first
fastapi
react
echarts
sqlite
```

## 3. Social Preview Image

Upload [`assets/branding/social-preview.png`](../assets/branding/social-preview.png) (`1280 × 640 px`) under:
**GitHub → Settings → General → Social preview → Edit → Upload an image...**

## 4. Recommended GitHub Discussions Categories

When the founder decides to enable Discussions:
1. **Announcements** *(maintainers only)* — Release candidates, beta updates, breaking changes.
2. **Q&A** — Setup, Windows 11 / macOS / Linux troubleshooting, BYOK configuration.
3. **Ideas & Roadmap** — Feature requests for M4 (`IndiaFNOEngine`) and India market coverage.
4. **Show & Tell** — Community option-chain snapshots, research desk templates, custom workflows.
5. **General** — Ecosystem discussion around **Bharat Trading Skills**.

## 5. Release Notes Template

```markdown
## TRIANGLE <version-tag>

> **Scope:** Local-first research & PAPER trading only. Live-money execution is disabled.

### Highlights
- ...

### Verified Checks
- Backend `pytest`: ...
- Frontend `vitest`: ...
- Production build (`tsc -b && vite build`): ...
- OS verification: Linux (verified) / macOS (unverified) / Windows 11 (unverified)

### Known Limitations
- Link to `guides/private-beta-known-limitations.md`

### Upgrade / Backup Reminder
Back up your local SQLite database in `agent/data/` before updating.
```

## 6. Optional GitHub Organization / Profile README Recommendation

If you later publish a **Bharat Trading Skills** organization or project profile repository (`.github/profile/README.md`), keep it concise:
- Lead with the **TRIANGLE** dark logo (`logo-dark.svg`) and one-line positioning.
- Link to the core repositories (`Triangle`, `triangle-website`), docs index, and contribution policy.
- Maintain strict honesty: clearly note **Private Alpha / Research & PAPER Trading Only**, with no invented user counts, certifications, or live performance claims.
