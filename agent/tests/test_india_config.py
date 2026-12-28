"""Unit tests for Triangle's India-only defaults and helpers."""

from __future__ import annotations

import pytest

from src.india_config import (
    DEFAULT_BENCHMARK,
    DEFAULT_CURRENCY,
    DEFAULT_CURRENCY_SYMBOL,
    DEFAULT_EXCHANGE,
    DEFAULT_MARKET,
    DEFAULT_TIMEZONE,
    MARKET_CLOSE_IST,
    MARKET_OPEN_IST,
    NIFTY_CORE_UNIVERSE,
    format_inr,
    normalize_indian_symbol,
)


def test_core_defaults() -> None:
    assert DEFAULT_MARKET == "india_equity"
    assert DEFAULT_EXCHANGE == "NSE"
    assert DEFAULT_BENCHMARK == "^NSEI"
    assert DEFAULT_CURRENCY == "INR"
    assert DEFAULT_CURRENCY_SYMBOL == "₹"
    assert DEFAULT_TIMEZONE == "Asia/Kolkata"
    assert MARKET_OPEN_IST == "09:15"
    assert MARKET_CLOSE_IST == "15:30"
    assert all(sym.endswith(".NS") for sym in NIFTY_CORE_UNIVERSE)


@pytest.mark.parametrize(
    ("raw", "exchange", "expected"),
    [
        ("RELIANCE", "NSE", "RELIANCE.NS"),
        ("  tcs  ", "NSE", "TCS.NS"),
        ("INFY", "BSE", "INFY.BO"),
        ("500325.BO", "NSE", "500325.BO"),
        ("M&M.NS", "NSE", "M&M.NS"),
        ("BAJAJ-AUTO", "NSE", "BAJAJ-AUTO.NS"),
        ("NIFTY 50", "NSE", "^NSEI"),
        ("banknifty", "NSE", "^NSEBANK"),
        ("SENSEX", "BSE", "^BSESN"),
        ("^NSEI", "NSE", "^NSEI"),
    ],
)
def test_normalize_indian_symbol(raw: str, exchange: str, expected: str) -> None:
    assert normalize_indian_symbol(raw, exchange=exchange) == expected


def test_normalize_indian_symbol_errors() -> None:
    with pytest.raises(ValueError, match="empty"):
        normalize_indian_symbol("   ")
    with pytest.raises(ValueError, match="Unsupported"):
        normalize_indian_symbol("RELIANCE", exchange="NASDAQ")
    with pytest.raises(ValueError, match="Invalid"):
        normalize_indian_symbol("RELIANCE!")


@pytest.mark.parametrize(
    ("amount", "decimals", "expected"),
    [
        (0, 2, "₹0.00"),
        (999.5, 2, "₹999.50"),
        (1000, 0, "₹1,000"),
        (123456.78, 2, "₹1,23,456.78"),
        (1234567.5, 2, "₹12,34,567.50"),
        (10000000, 0, "₹1,00,00,000"),
        (-250000, 0, "-₹2,50,000"),
    ],
)
def test_format_inr(amount: float, decimals: int, expected: str) -> None:
    assert format_inr(amount, decimals=decimals) == expected
