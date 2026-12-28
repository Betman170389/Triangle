"""Triangle India-only market defaults and helpers (NSE, BSE & NFO).

Centralizes market conventions for Indian equities and derivatives so the
backend, CLI, backtest runner, and future broker adapters share one source of
truth for IST session timing, INR formatting, index benchmarks, and symbol
normalization.
"""

from __future__ import annotations

import re

# Core Triangle defaults
DEFAULT_MARKET: str = "india_equity"
DEFAULT_EXCHANGE: str = "NSE"
SUPPORTED_EXCHANGES: tuple[str, ...] = ("NSE", "BSE", "NFO")
DEFAULT_BENCHMARK: str = "^NSEI"
DEFAULT_CURRENCY: str = "INR"
DEFAULT_CURRENCY_SYMBOL: str = "₹"
DEFAULT_LOCALE: str = "en-IN"
DEFAULT_TIMEZONE: str = "Asia/Kolkata"

# NSE / BSE regular equity market hours (IST)
PRE_OPEN_START_IST: str = "09:00"
PRE_OPEN_END_IST: str = "09:15"
MARKET_OPEN_IST: str = "09:15"
MARKET_CLOSE_IST: str = "15:30"

# Benchmark index ticker mapping (Yahoo Finance convention)
INDEX_BENCHMARKS: dict[str, str] = {
    "NIFTY": "^NSEI",
    "NIFTY50": "^NSEI",
    "NIFTY 50": "^NSEI",
    "BANKNIFTY": "^NSEBANK",
    "NIFTYBANK": "^NSEBANK",
    "NIFTY BANK": "^NSEBANK",
    "FINNIFTY": "NIFTY_FIN_SERVICE.NS",
    "SENSEX": "^BSESN",
    "INDIAVIX": "^INDIAVIX",
}

# Liquid starter universe (NSE large-cap / NIFTY 50 constituents)
NIFTY_CORE_UNIVERSE: tuple[str, ...] = (
    "RELIANCE.NS",
    "TCS.NS",
    "HDFCBANK.NS",
    "INFY.NS",
    "ICICIBANK.NS",
    "BHARTIARTL.NS",
    "SBIN.NS",
    "LT.NS",
    "ITC.NS",
    "KOTAKBANK.NS",
    "AXISBANK.NS",
    "BAJFINANCE.NS",
    "MARUTI.NS",
    "M&M.NS",
    "SUNPHARMA.NS",
)

_EXCHANGE_SUFFIXES: dict[str, str] = {
    "NSE": ".NS",
    "BSE": ".BO",
}

_VALID_BARE_TICKER = re.compile(r"^[A-Z0-9&\-]+$")


def normalize_indian_symbol(symbol: str, exchange: str = DEFAULT_EXCHANGE) -> str:
    """Normalize a user-supplied ticker to an NSE/BSE Yahoo-compatible symbol.

    Examples:
        >>> normalize_indian_symbol("RELIANCE")
        'RELIANCE.NS'
        >>> normalize_indian_symbol("tcs", exchange="BSE")
        'TCS.BO'
        >>> normalize_indian_symbol("NIFTY 50")
        '^NSEI'
        >>> normalize_indian_symbol("M&M.NS")
        'M&M.NS'
    """
    raw = symbol.strip().upper()
    if not raw:
        raise ValueError("Symbol cannot be empty")

    if raw in INDEX_BENCHMARKS:
        return INDEX_BENCHMARKS[raw]

    if raw.startswith("^") or raw.endswith((".NS", ".BO")):
        return raw

    ex = exchange.strip().upper()
    if ex not in _EXCHANGE_SUFFIXES:
        raise ValueError(
            f"Unsupported Indian cash exchange {exchange!r}; expected NSE or BSE"
        )

    if not _VALID_BARE_TICKER.match(raw):
        raise ValueError(f"Invalid Indian ticker symbol: {symbol!r}")

    return f"{raw}{_EXCHANGE_SUFFIXES[ex]}"


def format_inr(amount: float, decimals: int = 2) -> str:
    """Format a number in Indian Rupees with lakh/crore comma grouping.

    Examples:
        >>> format_inr(1234567.5)
        '₹12,34,567.50'
        >>> format_inr(-250000, decimals=0)
        '-₹2,50,000'
    """
    sign = "-" if amount < 0 else ""
    abs_val = abs(amount)
    formatted = f"{abs_val:.{decimals}f}"
    if "." in formatted:
        int_part, frac_part = formatted.split(".", 1)
        frac_suffix = f".{frac_part}"
    else:
        int_part, frac_suffix = formatted, ""

    if len(int_part) > 3:
        last_three = int_part[-3:]
        rest = int_part[:-3]
        groups: list[str] = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        int_part = ",".join(reversed(groups)) + "," + last_three

    return f"{sign}{DEFAULT_CURRENCY_SYMBOL}{int_part}{frac_suffix}"
