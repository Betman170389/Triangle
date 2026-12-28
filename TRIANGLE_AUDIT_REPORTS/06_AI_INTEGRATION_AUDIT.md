# 06 — AI & Automation Audit

## Architecture Inventory
- **Agent Kernel:** `agent/src/agent/` (`runtime.py`, `loop_driver.py`, `loop_conversation.py`, `loop_state.py`, `loop_streaming.py`, `loop_watchdog.py`) and `agent/src/kernel/`
- **Multi-Agent Desk:** `agent/src/desk/` — **29 roles** (`26` India-compatible) and **31 team templates** (`27` India-compatible), filtered via `agent/src/india_registry.py`
- **Skills Library:** `agent/src/skills/` — **86 skills** (`68` India-compatible)
- **LLM Providers:** Configured via `agent/.env` (`openrouter`, `openai`, `anthropic`, `openai-codex`, `copilot`, `claude-cli`) using `langchain-core` & `langchain-openai`
- **Triangle Prompt Injection:** `agent/src/agent/runtime.py:438-449` prepends `TRIANGLE_SYSTEM_PROMPT` on default turns when `TRIANGLE_INDIA_ONLY` is enabled (defaults to `true`)

## Key Findings
- **Strengths:** Real tool-calling ReAct loop (not a fake UI mockup), stall watchdog (`loop_watchdog.py`), background wake isolation (`runtime.py:431-435`), token/decision budget tracking (`live/runtime/decision_budget.py`), and grounding checks (`desk/grounding.py`, `desk/figures.py`).
- **Finding `AI-01` (HIGH — `NOT VERIFIED` Live):** No LLM API key was configured in this audit environment; end-to-end streaming, tool calling, fallback behavior, and India prompt adherence were **NOT VERIFIED** live against a real LLM provider.
- **Finding `AI-02` (MEDIUM):** `runtime.py:442` checks `if "Triangle" not in base_sys:` as a deduplication guard — brittle string check; should use a dedicated marker or flag.
- **Finding `AI-03` (MEDIUM):** Multi-tenant token-cost quotas and per-user LLM billing caps do not exist (single-user `.env` model).
- **Finding `AI-04` (LOW):** Desk UI (`frontend/src/pages/Desk.tsx`) is not yet wired to filter roles/templates using `GET /api/triangle/registry`.
