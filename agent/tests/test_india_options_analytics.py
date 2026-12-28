"""Unit tests for Triangle's NSE/NFO options chain analytics."""

from __future__ import annotations

from datetime import date

import pytest

from src.india_options_analytics import (
    OptionStrikeRow,
    analyze_options_chain,
    compute_max_pain,
    trading_days_until,
)


def _sample_chain() -> list[OptionStrikeRow]:
    return [
        OptionStrikeRow(strike=24800, call_oi=100_000, put_oi=500_000, call_volume=5_000, put_volume=25_000, call_ltp=260, put_ltp=45),
        OptionStrikeRow(strike=24900, call_oi=200_000, put_oi=450_000, call_volume=10_000, put_volume=20_000, call_ltp=190, put_ltp=75),
        OptionStrikeRow(strike=25000, call_oi=600_000, put_oi=650_000, call_volume=40_000, put_volume=42_000, call_ltp=130, put_ltp=120),
        OptionStrikeRow(strike=25100, call_oi=700_000, put_oi=200_000, call_volume=30_000, put_volume=12_000, call_ltp=80, put_ltp=175),
        OptionStrikeRow(strike=25200, call_oi=800_000, put_oi=100_000, call_volume=25_000, put_volume=5_000, call_ltp=45, put_ltp=240),
    ]


def test_analyze_options_chain() -> None:
    summary = analyze_options_chain(
        underlying="NIFTY",
        spot_price=25_010.0,
        rows=_sample_chain(),
        expiry=date(2026, 12, 31),
        as_of_date=date(2026, 12, 28),
    )
    assert summary.underlying == "NIFTY"
    assert summary.atm_strike == 25_000.0
    assert summary.atm_straddle_price == 250.0
    assert summary.implied_move_pct == 1.0
    assert summary.total_call_oi == 2_400_000
    assert summary.total_put_oi == 1_900_000
    assert summary.pcr_oi == round(1_900_000 / 2_400_000, 4)
    assert summary.resistance_strike == 25_200.0
    assert summary.support_strike == 25_000.0
    assert summary.days_to_expiry == 3
    assert summary.trading_days_to_expiry == 3


def test_compute_max_pain_and_errors() -> None:
    pain_strike = compute_max_pain(_sample_chain())
    assert pain_strike in {24800.0, 24900.0, 25000.0, 25100.0, 25200.0}
    assert trading_days_until(date(2026, 12, 28), start=date(2026, 12, 24)) == 1  # skips Christmas & weekend
    with pytest.raises(ValueError, match="empty"):
        compute_max_pain([])
