"""Options chain analytics for Indian F&O (NIFTY, BANKNIFTY, FINNIFTY & stocks).

Pure-Python analyzer computing:
  - Put-Call Ratio (PCR) by Open Interest and Volume
  - Max Pain strike
  - ATM strike & straddle price (implied move)
  - Immediate support (highest Put OI) and resistance (highest Call OI)
  - Time-to-expiry countdown in IST (trading days remaining)
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional, Sequence

from src.india_calendar import IST, is_trading_day


@dataclass(frozen=True)
class OptionStrikeRow:
    """Single strike row from an NSE/NFO options chain snapshot."""

    strike: float
    call_oi: int = 0
    put_oi: int = 0
    call_volume: int = 0
    put_volume: int = 0
    call_ltp: float = 0.0
    put_ltp: float = 0.0


@dataclass(frozen=True)
class OptionsChainSummary:
    """Aggregated market-structure summary for an Indian F&O expiry."""

    underlying: str
    spot_price: float
    total_call_oi: int
    total_put_oi: int
    pcr_oi: Optional[float]
    pcr_volume: Optional[float]
    max_pain_strike: float
    atm_strike: float
    atm_straddle_price: float
    implied_move_pct: Optional[float]
    resistance_strike: float
    support_strike: float
    days_to_expiry: Optional[int] = None
    trading_days_to_expiry: Optional[int] = None


def trading_days_until(expiry: date, start: Optional[date] = None) -> int:
    """Count NSE trading days remaining from ``start`` (exclusive) to ``expiry`` (inclusive)."""
    base = datetime.now(tz=IST).date() if start is None else start
    if expiry <= base:
        return 0
    count = 0
    cursor = date.fromordinal(base.toordinal() + 1)
    while cursor <= expiry:
        if is_trading_day(cursor):
            count += 1
        cursor = date.fromordinal(cursor.toordinal() + 1)
    return count


def compute_max_pain(rows: Sequence[OptionStrikeRow]) -> float:
    """Return the strike price that minimizes total option buyer payoff at expiry."""
    if not rows:
        raise ValueError("Options chain rows cannot be empty")

    strikes = sorted({row.strike for row in rows})
    best_strike = strikes[0]
    min_pain = float("inf")

    for settlement in strikes:
        pain = 0.0
        for row in rows:
            if settlement > row.strike:
                pain += (settlement - row.strike) * max(row.call_oi, 0)
            if settlement < row.strike:
                pain += (row.strike - settlement) * max(row.put_oi, 0)
        if pain < min_pain:
            min_pain = pain
            best_strike = settlement

    return float(best_strike)


def analyze_options_chain(
    *,
    underlying: str,
    spot_price: float,
    rows: Sequence[OptionStrikeRow],
    expiry: Optional[date] = None,
    as_of_date: Optional[date] = None,
) -> OptionsChainSummary:
    """Compute PCR, Max Pain, ATM straddle, support/resistance, and expiry countdown."""
    if spot_price <= 0:
        raise ValueError("spot_price must be positive")
    if not rows:
        raise ValueError("Options chain rows cannot be empty")

    total_call_oi = sum(max(r.call_oi, 0) for r in rows)
    total_put_oi = sum(max(r.put_oi, 0) for r in rows)
    total_call_vol = sum(max(r.call_volume, 0) for r in rows)
    total_put_vol = sum(max(r.put_volume, 0) for r in rows)

    pcr_oi = round(total_put_oi / total_call_oi, 4) if total_call_oi > 0 else None
    pcr_volume = round(total_put_vol / total_call_vol, 4) if total_call_vol > 0 else None

    max_pain = compute_max_pain(rows)
    atm_row = min(rows, key=lambda r: abs(r.strike - spot_price))
    straddle = round(max(atm_row.call_ltp, 0.0) + max(atm_row.put_ltp, 0.0), 2)
    implied_move_pct = round((straddle / spot_price) * 100.0, 2) if straddle > 0 else None

    resistance_row = max(rows, key=lambda r: r.call_oi)
    support_row = max(rows, key=lambda r: r.put_oi)

    dte: Optional[int] = None
    tdte: Optional[int] = None
    if expiry is not None:
        base = datetime.now(tz=IST).date() if as_of_date is None else as_of_date
        dte = max((expiry - base).days, 0)
        tdte = trading_days_until(expiry, start=base)

    return OptionsChainSummary(
        underlying=underlying.strip().upper(),
        spot_price=float(spot_price),
        total_call_oi=total_call_oi,
        total_put_oi=total_put_oi,
        pcr_oi=pcr_oi,
        pcr_volume=pcr_volume,
        max_pain_strike=max_pain,
        atm_strike=float(atm_row.strike),
        atm_straddle_price=straddle,
        implied_move_pct=implied_move_pct,
        resistance_strike=float(resistance_row.strike),
        support_strike=float(support_row.strike),
        days_to_expiry=dte,
        trading_days_to_expiry=tdte,
    )
