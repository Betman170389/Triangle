"""NSE / BSE trading calendar, holiday awareness, and IST session helpers.

Covers weekend closures and exchange holidays for 2025–2026 (configurable via
custom holiday sets so new annual NSE circulars can be plugged in without code
changes).
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Iterable, Optional
from zoneinfo import ZoneInfo

from src.india_config import (
    DEFAULT_TIMEZONE,
    MARKET_CLOSE_IST,
    MARKET_OPEN_IST,
    PRE_OPEN_START_IST,
)

IST = ZoneInfo(DEFAULT_TIMEZONE)

# Standard NSE/BSE trading holidays (MM-DD fixed dates and annual lists).
# Note: Verify against the official annual NSE circular each year.
NSE_HOLIDAYS: frozenset[date] = frozenset(
    {
        # 2025
        date(2025, 2, 26),   # Mahashivratri
        date(2025, 3, 14),   # Holi
        date(2025, 3, 31),   # Id-Ul-Fitr (Ramadan Eid)
        date(2025, 4, 10),   # Shri Mahavir Jayanti
        date(2025, 4, 14),   # Dr. Baba Saheb Ambedkar Jayanti
        date(2025, 4, 18),   # Good Friday
        date(2025, 5, 1),    # Maharashtra Day
        date(2025, 8, 15),   # Independence Day
        date(2025, 8, 27),   # Ganesh Chaturthi
        date(2025, 10, 2),   # Mahatma Gandhi Jayanti / Dussehra
        date(2025, 10, 21),  # Diwali Laxmi Pujan
        date(2025, 10, 22),  # Diwali-Balipratipada
        date(2025, 11, 5),   # Prakash Gurpurb Sri Guru Nanak Dev
        date(2025, 12, 25),  # Christmas
        # 2026
        date(2026, 1, 26),   # Republic Day
        date(2026, 3, 3),    # Holi
        date(2026, 3, 26),   # Shri Ram Navami
        date(2026, 3, 31),   # Shri Mahavir Jayanti
        date(2026, 4, 3),    # Good Friday
        date(2026, 4, 14),   # Dr. Baba Saheb Ambedkar Jayanti
        date(2026, 5, 1),    # Maharashtra Day
        date(2026, 5, 28),   # Bakri Id
        date(2026, 6, 26),   # Muharram
        date(2026, 9, 14),   # Ganesh Chaturthi
        date(2026, 10, 2),   # Mahatma Gandhi Jayanti
        date(2026, 10, 20),  # Dussehra
        date(2026, 11, 10),  # Diwali-Balipratipada
        date(2026, 11, 24),  # Prakash Gurpurb Sri Guru Nanak Dev
        date(2026, 12, 25),  # Christmas
    }
)


def _parse_hhmm(hhmm: str) -> time:
    hour, minute = (int(part) for part in hhmm.split(":", 1))
    return time(hour, minute)


_OPEN_TIME = _parse_hhmm(MARKET_OPEN_IST)
_CLOSE_TIME = _parse_hhmm(MARKET_CLOSE_IST)
_PRE_OPEN_TIME = _parse_hhmm(PRE_OPEN_START_IST)


def is_trading_day(
    d: date,
    holidays: Optional[Iterable[date]] = None,
) -> bool:
    """Return True if ``d`` is a weekday and not in the exchange holiday set."""
    if d.weekday() >= 5:  # Saturday=5, Sunday=6
        return False
    holiday_set = NSE_HOLIDAYS if holidays is None else frozenset(holidays)
    return d not in holiday_set


def previous_trading_day(
    d: date,
    holidays: Optional[Iterable[date]] = None,
    inclusive: bool = False,
) -> date:
    """Return the most recent NSE/BSE trading day on or before ``d``."""
    holiday_set = NSE_HOLIDAYS if holidays is None else frozenset(holidays)
    cursor = d if inclusive else d - timedelta(days=1)
    while not is_trading_day(cursor, holidays=holiday_set):
        cursor -= timedelta(days=1)
    return cursor


def next_trading_day(
    d: date,
    holidays: Optional[Iterable[date]] = None,
    inclusive: bool = False,
) -> date:
    """Return the next NSE/BSE trading day on or after ``d``."""
    holiday_set = NSE_HOLIDAYS if holidays is None else frozenset(holidays)
    cursor = d if inclusive else d + timedelta(days=1)
    while not is_trading_day(cursor, holidays=holiday_set):
        cursor += timedelta(days=1)
    return cursor


def adjust_expiry_for_holiday(
    expiry: date,
    holidays: Optional[Iterable[date]] = None,
) -> date:
    """Shift an F&O expiry backward to the previous trading day if closed."""
    return previous_trading_day(expiry, holidays=holidays, inclusive=True)


def is_market_open_ist(
    dt: Optional[datetime] = None,
    *,
    include_pre_open: bool = False,
    holidays: Optional[Iterable[date]] = None,
) -> bool:
    """Return True if NSE/BSE cash/F&O markets are open at ``dt`` (IST)."""
    current = datetime.now(tz=IST) if dt is None else dt
    if current.tzinfo is None:
        current = current.replace(tzinfo=IST)
    else:
        current = current.astimezone(IST)

    if not is_trading_day(current.date(), holidays=holidays):
        return False

    start = _PRE_OPEN_TIME if include_pre_open else _OPEN_TIME
    t = current.time()
    return start <= t <= _CLOSE_TIME
