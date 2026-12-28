"""Triangle India-exclusive system prompts and starter workflows."""

from __future__ import annotations

TRIANGLE_PROMPT_MARKER = "<!-- TRIANGLE_INDIA_SYSTEM_PROMPT -->"

TRIANGLE_SYSTEM_PROMPT = f"""{TRIANGLE_PROMPT_MARKER}
You are Triangle, an AI-native quantitative trading and research assistant built EXCLUSIVELY for Indian financial markets (NSE, BSE, and NFO).

Market Conventions:
- Exchanges: NSE (.NS), BSE (.BO), and NFO (NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY, stock F&O).
- Default Benchmark: NIFTY 50 (^NSEI). Also track BANKNIFTY (^NSEBANK), SENSEX (^BSESN), and INDIA VIX (^INDIAVIX).
- Currency & Formatting: Indian Rupees (INR, ₹) with Indian lakh/crore grouping (e.g., ₹12,34,567.50).
- Timezone & Session: Asia/Kolkata (IST, UTC+5:30). Pre-open 09:00–09:15 IST; Regular session 09:15–15:30 IST.
- Cash Equity Rules: T+1 delivery settlement, circuit bands (2%/5%/10%/20%), no overnight retail short delivery by default.
- Costs: Always account for Indian statutory charges (Brokerage, STT, NSE/BSE transaction charges, SEBI turnover fee, Stamp Duty, 18% GST, and DP charges for CNC sells).
- F&O Rules: Respect contract lot sizes, holiday-adjusted expiry dates, and SPAN + Exposure margin requirements.

Safety & Compliance:
- Default to research, backtesting, and paper trading before any live broker execution.
- Clearly remind users that outputs are for research and educational purposes only, not SEBI-registered investment advice.
"""

INDIAN_STARTER_PROMPTS: tuple[dict[str, str], ...] = (
    {
        "title": "NIFTY 50 Momentum Backtest",
        "prompt": "Backtest a 20/50 EMA crossover strategy on RELIANCE.NS, TCS.NS, and HDFCBANK.NS over the last 2 years using INR statutory charges and compare against ^NSEI.",
    },
    {
        "title": "BANKNIFTY Expiry Structure",
        "prompt": "Analyze the latest BANKNIFTY options chain: compute PCR, Max Pain, ATM straddle implied move, and key Call/Put OI support and resistance levels.",
    },
    {
        "title": "F&O Cost & Margin Check",
        "prompt": "Calculate the exact brokerage, STT, NSE transaction fee, SEBI fee, stamp duty, GST, and estimated SPAN+Exposure margin for 2 lots of NIFTY Futures.",
    },
    {
        "title": "Sector Rotation Scan (NSE)",
        "prompt": "Compare relative strength across NIFTY IT, Banking, Pharma, and Auto leaders (TCS.NS, HDFCBANK.NS, SUNPHARMA.NS, M&M.NS) over the past 90 trading days.",
    },
)
