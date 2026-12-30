"""NSE F&O index and stock lot-size universe (configurable reference table).

NOTE: NSE periodically revises F&O lot sizes and eligibility lists. Always
verify against the latest NSE circular or your broker's instrument master
before live trading.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Optional, Union

# Major NSE Index Derivatives lot sizes
INDEX_LOT_SIZES: dict[str, int] = {
    "NIFTY": 75,
    "BANKNIFTY": 30,
    "FINNIFTY": 65,
    "MIDCPNIFTY": 120,
    "NIFTYNXT50": 25,
}

# Major liquid NSE Stock F&O lot sizes (sector-organized reference table)
STOCK_FNO_LOT_SIZES: dict[str, int] = {
    # Banking & Financial Services
    "HDFCBANK": 550,
    "ICICIBANK": 700,
    "SBIN": 750,
    "KOTAKBANK": 400,
    "AXISBANK": 625,
    "INDUSINDBK": 500,
    "BANDHANBNK": 2800,
    "FEDERALBNK": 5000,
    "IDFCFIRSTB": 7500,
    "PNB": 8000,
    "BANKBARODA": 2925,
    "BAJFINANCE": 125,
    "BAJAJFINSV": 500,
    "CHOLAFIN": 625,
    "SHRIRAMFIN": 300,
    "HDFCLIFE": 1100,
    "SBILIFE": 375,
    "ICICIGI": 500,
    # IT & Technology
    "TCS": 175,
    "INFY": 400,
    "WIPRO": 3000,
    "HCLTECH": 350,
    "TECHM": 600,
    "LTIM": 150,
    "PERSISTENT": 100,
    "COFORGE": 150,
    # Energy, Oil & Gas, Power
    "RELIANCE": 500,
    "ONGC": 1925,
    "BPCL": 1800,
    "IOC": 4875,
    "NTPC": 1500,
    "POWERGRID": 1800,
    "TATAPOWER": 1350,
    "ADANIENT": 300,
    "ADANIPORTS": 400,
    # Auto & Mobility
    "TATAMOTORS": 550,
    "MARUTI": 50,
    "M&M": 350,
    "BAJAJ-AUTO": 75,
    "EICHERMOT": 175,
    "HEROMOTOCO": 150,
    "TVSMOTOR": 350,
    # Pharma & Healthcare
    "SUNPHARMA": 350,
    "DRREDDY": 625,
    "CIPLA": 325,
    "DIVISLAB": 100,
    "LUPIN": 425,
    "APOLLOHOSP": 125,
    # FMCG & Consumer
    "ITC": 1600,
    "HINDUNILVR": 300,
    "NESTLEIND": 200,
    "BRITANNIA": 200,
    "TITAN": 175,
    "ASIANPAINT": 250,
    "TRENT": 100,
    # Metals, Infra & Telecom
    "TATASTEEL": 5500,
    "JSWSTEEL": 675,
    "HINDALCO": 1400,
    "VEDL": 1150,
    "COALINDIA": 2100,
    "LT": 150,
    "ULTRACEMCO": 50,
    "GRASIM": 250,
    "BHARTIARTL": 475,
    "INDIGO": 150,
    "HAL": 150,
    "BEL": 2850,
}

# Combined lookup table (indices + stocks)
ALL_FNO_LOT_SIZES: dict[str, int] = {
    **INDEX_LOT_SIZES,
    **STOCK_FNO_LOT_SIZES,
}


def load_universe_overrides(path: Optional[Union[str, Path]] = None) -> dict[str, int]:
    """Load optional NSE F&O lot-size overrides from a local CSV or JSON file.

    Supports:
      - CSV with columns ``symbol,lot_size``
      - JSON mapping ``{"SYMBOL": 500}`` or list ``[{"symbol": "SYMBOL", "lot_size": 500}]``

    Falls back to an empty dict when no path is supplied or env var is unset.
    Raises ``ValueError`` for invalid symbols or non-positive lot sizes.
    """
    raw_path = str(path) if path is not None else os.environ.get("TRIANGLE_FNO_UNIVERSE_FILE", "").strip()
    if not raw_path:
        return {}
    file_path = Path(raw_path)
    if not file_path.exists():
        raise FileNotFoundError(f"F&O universe override file not found: {file_path}")

    result: dict[str, int] = {}
    suffix = file_path.suffix.lower()

    def _add(sym: object, lot: object) -> None:
        key = str(sym).strip().upper().removesuffix(".NS").removesuffix(".BO")
        if not key:
            raise ValueError("Empty symbol in F&O universe override file.")
        try:
            lot_int = int(lot)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid lot_size for {key!r}: {lot!r}") from exc
        if lot_int <= 0:
            raise ValueError(f"lot_size must be positive for {key!r}, got {lot_int}.")
        result[key] = lot_int

    if suffix == ".csv":
        with file_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                _add(row.get("symbol", ""), row.get("lot_size"))
    elif suffix == ".json":
        data = json.loads(file_path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for sym, lot in data.items():
                _add(sym, lot)
        elif isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    raise ValueError("Each item in JSON universe list must be an object.")
                _add(item.get("symbol", ""), item.get("lot_size"))
        else:
            raise ValueError("JSON universe override must be an object or list.")
    else:
        raise ValueError(f"Unsupported F&O universe override format: {suffix}")

    return result


def list_fno_symbols(
    *,
    include_indices: bool = True,
    include_stocks: bool = True,
    overrides: Optional[dict[str, int]] = None,
) -> list[dict[str, object]]:
    """Return structured list of F&O symbols and reference lot sizes."""
    merged_overrides = {**load_universe_overrides(), **(overrides or {})}
    items: list[dict[str, object]] = []
    if include_indices:
        idx_map = {
            **INDEX_LOT_SIZES,
            **{k: v for k, v in merged_overrides.items() if k in INDEX_LOT_SIZES},
        }
        for sym, lot in sorted(idx_map.items()):
            items.append({"symbol": sym, "lot_size": lot, "kind": "INDEX"})
    if include_stocks:
        stk_map = {
            **STOCK_FNO_LOT_SIZES,
            **{k: v for k, v in merged_overrides.items() if k not in INDEX_LOT_SIZES},
        }
        for sym, lot in sorted(stk_map.items()):
            items.append({"symbol": sym, "lot_size": lot, "kind": "STOCK"})
    return items


def lookup_fno_lot_size(
    symbol: str,
    overrides: Optional[dict[str, int]] = None,
) -> int:
    """Resolve lot size for any index or stock F&O symbol."""
    key = symbol.strip().upper().removesuffix(".NS").removesuffix(".BO")
    table = {**ALL_FNO_LOT_SIZES, **load_universe_overrides(), **(overrides or {})}
    if key not in table:
        raise KeyError(
            f"Unknown NFO lot size for {symbol!r}; pass it via overrides or TRIANGLE_FNO_UNIVERSE_FILE."
        )
    return int(table[key])
