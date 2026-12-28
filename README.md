# ▲ Triangle

**AI-Native Trading & Quantitative Research Platform Built Exclusively for Indian Traders.**

![Status](https://img.shields.io/badge/Status-Private%20Development-orange?style=flat-square)
![Markets](https://img.shields.io/badge/Markets-NSE%20%7C%20BSE%20%7C%20NFO-0066CC?style=flat-square)
![Timezone](https://img.shields.io/badge/Timezone-IST%20(UTC%2B5%3A30)-FF9933?style=flat-square)
![License](https://img.shields.io/badge/Base%20License-MIT-green?style=flat-square)

> *Describe a strategy in plain English. Triangle researches, backtests, validates, and monitors it across NSE, BSE, and NFO — with Indian market rules, taxes, and expiry mechanics built in.*

---

## 🎯 Why Triangle?

Most AI trading tools are built for US stocks or crypto, ignoring Indian market structure. Triangle is built **exclusively for Indian traders**:

- **NSE & BSE Cash Equities** — T+1 settlement, circuit bands (2% / 5% / 10% / 20%), realistic Indian statutory costs (STT, stamp duty, SEBI turnover fee, NSE txn charges, GST, DP charge) already supported in [`agent/backtest/engines/india_equity.py`](agent/backtest/engines/india_equity.py).
- **NIFTY / BANKNIFTY / FINNIFTY & Stock F&O (NFO)** — First-class roadmap for lot sizes, weekly/monthly expiries, options chains, Greeks, margin estimation, and F&O statutory cost modeling.
- **IST Market Hours (`09:15 – 15:30 IST`)** — Market calendar, NSE holiday awareness, and intraday bar alignment designed around Indian trading sessions.
- **Paper Trading & Research First** — Strict separation between research, backtesting, out-of-sample validation, and paper trading before any broker execution.

---

## 🏗️ Architecture

Triangle builds upon the open-source MIT foundation of [`HKUDS/Vibe-Trading`](https://github.com/HKUDS/Vibe-Trading) (see [`README_UPSTREAM.md`](README_UPSTREAM.md), [`LICENSE`](LICENSE), and [`NOTICE`](NOTICE)):

- **`agent/`** — Python (3.11–3.14) FastAPI backend, ReAct multi-agent kernel, MCP server, vectorized & options backtesting engines (`india_equity.py`, `options_portfolio.py`, `option_strategies.py`).
- **`frontend/`** — React + TypeScript + Vite + Tailwind web workspace with charts, backtest reports, Alpha Zoo, and Options Lab.
- **`desktop/`** — Desktop packaging support.
- **`wiki/` & `guides/`** — Reference documentation from the upstream engine.

See [`TRIANGLE_INDIA_PLAN.md`](TRIANGLE_INDIA_PLAN.md) for the phased roadmap to make Triangle 100% India-only.

---

## 🚀 Quickstart (Local Development)

### Backend
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp agent/.env.example agent/.env
# Add your LLM API key (Gemini / OpenAI / Anthropic / Ollama) in agent/.env
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## 📜 Attribution & License

Triangle is built on top of [`HKUDS/Vibe-Trading`](https://github.com/HKUDS/Vibe-Trading), licensed under the **MIT License**.
The original [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE) files are preserved in full compliance with the MIT License.

---

## ⚖️ Disclaimer

Triangle is software for **quantitative research, education, backtesting, and workflow automation**. It is **not** SEBI-registered investment advice, and past backtest performance does not guarantee future returns. Always verify statutory charges and tax rates against your broker's current schedule.
