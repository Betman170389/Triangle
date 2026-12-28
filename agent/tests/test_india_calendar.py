"""Unit tests for NSE/BSE trading calendar and IST market hours."""

from __future__ import annotations

from datetime import date, datetime, timezone

from src.india_calendar import (
    IST,
    adjust_expiry_for_holiday,
    is_market_open_ist,
    is_trading_day,
    next_trading_day,
    previous_trading_day,
)


def test_weekends_and_holidays() -> None:
    assert not is_trading_day(date(2026, 12, 26))  # Saturday
    assert not is_trading_day(date(2026, 12, 27))  # Sunday
    assert is_trading_day(date(2026, 12, 28))      # Monday
    assert not is_trading_day(date(2026, 1, 26))   # Republic Day
    assert not is_trading_day(date(2026, 12, 25))  # Christmas


def test_previous_and_next_trading_day() -> None:
    # Friday 2026-12-25 is Christmas; weekend is Dec 26-27
    assert previous_trading_day(date(2026, 12, 28)) == date(2026, 12, 24)
    assert next_trading_day(date(2026, 12, 24)) == date(2026, 12, 28)
    assert adjust_expiry_for_holiday(date(2026, 12, 25)) == date(2026, 12, 24)
    assert adjust_expiry_for_holiday(date(2026, 12, 24)) == date(2026, 12, 24)


def test_is_market_open_ist() -> None:
    # 2026-12-28 (Monday) 10:00 IST == 04:30 UTC
    assert is_market_open_ist(datetime(2026, 12, 28, 10, 0, tzinfo=IST))
    assert is_market_open_ist(datetime(2026, 12, 28, 4, 30, tzinfo=timezone.utc))
    # Pre-open 09:05 IST
    assert not is_market_open_ist(datetime(2026, 12, 28, 9, 5, tzinfo=IST))
    assert is_market_open_ist(
        datetime(2026, 12, 28, 9, 5, tzinfo=IST),
        include_pre_open=True,
    )
    # After close 15:35 IST
    assert not is_market_open_ist(datetime(2026, 12, 28, 15, 35, tzinfo=IST))
    # Holiday 11:00 IST (Christmas 2026)
    assert not is_market_open_ist(datetime(2026, 12, 25, 11, 0, tzinfo=IST))
