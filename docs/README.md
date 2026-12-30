# TRIANGLE Documentation Index

Welcome to the official technical documentation for **TRIANGLE** — *An India-First AI-Native Quantitative Trading Platform* (part of the **Bharat Trading Skills** ecosystem).

> **Release Baseline:** Frozen Private Beta Release Candidate [`rc-private-beta-v1`](../CHANGELOG.md) (`e24bd5e79306037523377653cc35b2f26e48119d`).
> **Scope Notice:** TRIANGLE is a local-first research and **PAPER trading** platform. Live-money execution is not enabled.

---

## Core Documentation

| Section | Description |
| :--- | :--- |
| [**Installation & Setup**](installation/README.md) | Step-by-step verified installation for **Windows 11**, **macOS**, and **Linux/Ubuntu**, including BYOK configuration, restart, backup, troubleshooting, and uninstallation. |
| [**Verified Features**](features/README.md) | Detailed breakdown of every implemented and verified feature (what it does, why it matters, who benefits, how to access it, and current limitations). |
| [**System Architecture**](architecture/README.md) | Full architecture documentation with **5 Mermaid diagrams**: system overview, request flow, paper order lifecycle, AI provider integration, and local runtime flow. |
| [**API Reference**](api/README.md) | Complete documentation of the `/api/triangle/*` surface, key unified FastAPI routes, request validation (`extra="forbid"`), and error codes. |
| [**Security & Safety**](security/README.md) | Local-first security boundaries, BYOK key handling, CSRF/Origin guards, ₹5,00,000 backend paper safety cap, SQLite WAL integrity, and zero-telemetry posture. |
| [**Use Cases & User Guide**](user-guide/README.md) | Practical workflows for 8 audiences (independent traders, options traders, quants, strategy devs, learners, AI enthusiasts, FinTech devs, OSS contributors). |
| [**Development & Contributing**](development/README.md) | Local dev workflow, test suites (`pytest`, `vitest`, `tsc`, `vite build`), quality gates, and PR checklist. |
| [**Troubleshooting**](troubleshooting/README.md) | Common installation, port conflict, offline news, broker credential, and SQLite recovery solutions. |
| [**Roadmap**](roadmap/README.md) | Pointer to the root [ROADMAP.md](../ROADMAP.md) covering completed milestones, active private beta, and planned M4–M6 work. |
| [**GitHub Presentation Kit**](github-presentation.md) | Recommended repository description, topics, discussion categories, release notes template, and optional org/profile README. |

---

## Project & Community Governance

- [Root README](../README.md) — Product overview, screenshot gallery, and quickstart.
- [Brand Asset Usage Guide](../assets/branding/README.md) — Logos, icons, social preview, color tokens, and typography rules.
- [CONTRIBUTING.md](../CONTRIBUTING.md) — Upstream contribution workflow and coding conventions.
- [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) — Community standards.
- [SECURITY.md](../SECURITY.md) — Vulnerability reporting policy.
- [SUPPORT.md](../SUPPORT.md) — Where to ask questions and report issues.
- [GOVERNANCE.md](../GOVERNANCE.md) — Project stewardship and decision-making model.
- [CHANGELOG.md](../CHANGELOG.md) — Verified milestone history and release notes.
- [ROADMAP.md](../ROADMAP.md) — Completed, current, and future development phases.

---

## Private Beta & Operational Guides (`guides/`)

Existing operational guides preserved in [`guides/`](../guides/):

- [`guides/unified-setup.md`](../guides/unified-setup.md) — Unified single-command runtime reference.
- [`guides/private-beta-onboarding.md`](../guides/private-beta-onboarding.md) — Private beta onboarding overview.
- [`guides/private-beta-tester-guide.md`](../guides/private-beta-tester-guide.md) — Step-by-step tester guide (`TC-01` to `TC-12`).
- [`guides/private-beta-feedback-template.md`](../guides/private-beta-feedback-template.md) — Structured defect & feedback template.
- [`guides/private-beta-known-limitations.md`](../guides/private-beta-known-limitations.md) — Honest list of current beta limitations.
- [`guides/india-fno-engine-spec.md`](../guides/india-fno-engine-spec.md) — Planned Milestone 4 backtester specification (not yet implemented).
- [`guides/release-readiness-m3.md`](../guides/release-readiness-m3.md) — M3 release-readiness summary.
- [`guides/triangle-use-cases.md`](../guides/triangle-use-cases.md) — Early Indian-market use-case notes.
