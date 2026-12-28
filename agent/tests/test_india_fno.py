"""Unit tests for India NFO F&O contract, expiry, cost, and margin model."""

from __future__ import annotations

from datetime import date

import pytest

from backtest.engines.india_fno import (
    calculate_fno_charges,
    estimate_margin,
    get_lot_size,
    monthly_expiry_date,
    round_lots,
)


def test_lot_size_and_rounding() -> None:
    assert get_lot_size("NIFTY") == 75
    assert get_lot_size("banknifty.ns") == 30
    assert get_lot_size("RELIANCE", overrides={"RELIANCE": 500}) == 500
    with pytest.raises(KeyError):
        get_lot_size("UNKNOWN")

    assert round_lots(200, 75) == 150
    assert round_lots(74, 75) == 0
    assert round_lots(-10, 75) == 0


def test_monthly_expiry_date() -> None:
    # Last Thursday of Dec 2026 is Dec 31 (Thursday, not a holiday)
    assert monthly_expiry_date(2026, 12) == date(2026, 12, 31)
    # If Dec 31 is forced as a holiday, shifts backward to Dec 30
    assert monthly_expiry_date(2026, 12, holidays={date(2026, 12, 31)}) == date(2026, 12, 30)


def test_fno_charges_futures_and_options() -> None:
    fut_buy = calculate_fno_charges(
        instrument="FUT", side="BUY", price=25000.0, quantity=75
    )
    assert fut_buy.turnover == 1_875_000.0
    assert fut_buy.brokerage == 20.0
    assert fut_buy.stt == 0.0
    assert fut_buy.stamp_duty == 37.5
    assert fut_buy.total > 0

    fut_sell = calculate_fno_charges(
        instrument="FUT", side="SELL", price=25000.0, quantity=75
    )
    assert fut_sell.stt == 375.0
    assert fut_sell.stamp_duty == 0.0

    opt_sell = calculate_fno_charges(
        instrument="OPT", side="SELL", price=120.0, quantity=75
    )
    assert opt_sell.turnover == 9_000.0
    assert opt_sell.stt == 9.0
    assert opt_sell.brokerage == 20.0
    assert opt_sell.total > 20.0


def test_estimate_margin() -> None:
    # Long option: premium only
    assert estimate_margin(
        instrument="OPT", side="BUY", spot_price=25000, quantity=75, option_premium=120
    ) == 9_000.0
    # Short option / futures: 15% default (12% SPAN + 3% exposure)
    assert estimate_margin(
        instrument="FUT", side="BUY", spot_price=25000, quantity=75
    ) == 281_250.0
    assert estimate_margin(
        instrument="OPT", side="SELL", spot_price=25000, quantity=75, option_premium=120
    ) == 281_250.0
