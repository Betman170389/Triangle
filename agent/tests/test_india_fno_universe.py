"""Unit tests for NSE F&O index + stock lot-size universe."""

from __future__ import annotations

import pytest

from backtest.engines.india_fno import get_lot_size
from src.india_fno_universe import (
    ALL_FNO_LOT_SIZES,
    INDEX_LOT_SIZES,
    STOCK_FNO_LOT_SIZES,
    list_fno_symbols,
    lookup_fno_lot_size,
)


def test_fno_universe_contains_indices_and_stocks() -> None:
    assert len(INDEX_LOT_SIZES) == 5
    assert len(STOCK_FNO_LOT_SIZES) >= 50
    assert len(ALL_FNO_LOT_SIZES) == len(INDEX_LOT_SIZES) + len(STOCK_FNO_LOT_SIZES)

    assert get_lot_size("NIFTY") == 75
    assert get_lot_size("RELIANCE.NS") == 500
    assert get_lot_size("TCS") == 175
    assert lookup_fno_lot_size("hdfcbank.ns") == 550
    assert lookup_fno_lot_size("M&M") == 350

    items = list_fno_symbols()
    assert len(items) == len(ALL_FNO_LOT_SIZES)
    with pytest.raises(KeyError):
        lookup_fno_lot_size("NOT_AN_FNO_STOCK")
