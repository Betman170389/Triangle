# Governance

**TRIANGLE** is developed under the **Bharat Trading Skills** ecosystem.

## Current Project Stage
- **Status:** Private Alpha / Controlled Private Beta (`rc-private-beta-v1`)
- **Model:** Founder-maintained, invite-only collaboration with a roadmap toward broader open-source participation.

## Decision-Making
1. **Founder / Lead Maintainer:** Holds final decision authority on architecture, safety boundaries, releases, licensing, and repository visibility.
2. **Contributors & Beta Testers:** Influence priorities through reproducible bug reports (`P0`–`P3`), focused pull requests, and documented testing feedback.
3. **Safety-First Rule:** No change that weakens `PAPER` mode defaults, the ₹5,00,000 backend order cap, CSRF/Origin protections, or honest data-source labelling is merged without explicit security review and founder approval.

## Code Review & Release Policy
- All work happens on dedicated feature branches — no direct pushes to `main`.
- Frozen release checkpoints (such as `rc-private-beta-v1`) are never rewritten or moved.
- Releases require passing tests, clean production builds, and updated documentation.
