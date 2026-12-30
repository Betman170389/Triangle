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


def test_fno_universe_csv_and_json_overrides(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    from src.india_fno_universe import load_universe_overrides

    csv_file = tmp_path / "nse_fno.csv"
    csv_file.write_text("symbol,lot_size\nZOMATO,2000\nNIFTY,50\n", encoding="utf-8")
    monkeypatch.setenv("TRIANGLE_FNO_UNIVERSE_FILE", str(csv_file))

    assert load_universe_overrides() == {"ZOMATO": 2000, "NIFTY": 50}
    assert lookup_fno_lot_size("ZOMATO.NS") == 2000
    assert lookup_fno_lot_size("NIFTY") == 50

    items = list_fno_symbols()
    assert any(item["symbol"] == "ZOMATO" and item["lot_size"] == 2000 for item in items)

    json_file = tmp_path / "nse_fno.json"
    json_file.write_text('[{"symbol": "JIOFIN", "lot_size": 1000}]', encoding="utf-8")
    monkeypatch.setenv("TRIANGLE_FNO_UNIVERSE_FILE", str(json_file))
    assert lookup_fno_lot_size("JIOFIN") == 1000

    bad_file = tmp_path / "bad.csv"
    bad_file.write_text("symbol,lot_size\nBAD,-10\n", encoding="utf-8")
    with pytest.raises(ValueError, match="positive"):
        load_universe_overrides(bad_file)

    with pytest.raises(FileNotFoundError):
        load_universe_overrides(tmp_path / "does_not_exist.csv")

