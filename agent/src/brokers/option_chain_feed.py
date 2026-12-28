"""Unified live NFO option-chain feed adapter (Dhan HQ, Fyers v3, Zerodha Kite, Angel One).

Uses stdlib ``urllib`` (zero extra dependencies) and normalizes broker JSON
responses into Triangle's :class:`OptionStrikeRow` list so they flow straight
into :func:`src.india_options_analytics.analyze_options_chain`.

Credentials are strictly read from local environment variables.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import date
from typing import Any, Mapping, Optional

from src.brokers.india_broker import BrokerSafetyError
from src.india_options_analytics import (
    OptionStrikeRow,
    OptionsChainSummary,
    analyze_options_chain,
)

# Common NSE security/index IDs for Dhan v2 option chain requests
DHAN_UNDERLYING_IDS: dict[str, tuple[int, str]] = {
    "NIFTY": (13, "IDX_I"),
    "BANKNIFTY": (25, "IDX_I"),
    "FINNIFTY": (27, "IDX_I"),
    "MIDCPNIFTY": (442, "IDX_I"),
}


def _http_json(
    url: str,
    *,
    headers: dict[str, str],
    payload: Optional[dict[str, Any]] = None,
    timeout: float = 10.0,
) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json", **headers},
        method="POST" if payload is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Option chain HTTP {exc.code}: {detail}") from exc


def parse_dhan_option_chain(payload: dict[str, Any]) -> tuple[float, list[OptionStrikeRow]]:
    """Parse Dhan HQ v2 ``/optionchain`` JSON into ``(spot_price, rows)``."""
    data = payload.get("data", {})
    spot = float(data.get("last_price", 0.0))
    oc = data.get("oc", {}) or {}
    rows: list[OptionStrikeRow] = []
    for strike_str, legs in sorted(oc.items(), key=lambda kv: float(kv[0])):
        ce = legs.get("ce", {}) or {}
        pe = legs.get("pe", {}) or {}
        rows.append(
            OptionStrikeRow(
                strike=float(strike_str),
                call_oi=int(ce.get("oi", 0) or 0),
                put_oi=int(pe.get("oi", 0) or 0),
                call_volume=int(ce.get("volume", 0) or 0),
                put_volume=int(pe.get("volume", 0) or 0),
                call_ltp=float(ce.get("last_price", 0.0) or 0.0),
                put_ltp=float(pe.get("last_price", 0.0) or 0.0),
            )
        )
    return spot, rows


def fetch_option_chain_dhan(
    underlying: str,
    expiry: date,
    *,
    env: Optional[Mapping[str, str]] = None,
    timeout: float = 10.0,
) -> OptionsChainSummary:
    """Fetch and analyze a live NFO option chain from Dhan HQ v2."""
    store = os.environ if env is None else env
    client_id = store.get("DHAN_CLIENT_ID", "").strip()
    token = store.get("DHAN_ACCESS_TOKEN", "").strip()
    if not client_id or not token:
        raise BrokerSafetyError(
            "Missing DHAN_CLIENT_ID or DHAN_ACCESS_TOKEN for live option chain feed."
        )
    key = underlying.strip().upper()
    if key not in DHAN_UNDERLYING_IDS:
        raise ValueError(
            f"Unknown Dhan underlying ID for {underlying!r}; supported: {sorted(DHAN_UNDERLYING_IDS)}"
        )
    sec_id, seg = DHAN_UNDERLYING_IDS[key]
    raw = _http_json(
        "https://api.dhan.co/v2/optionchain",
        headers={"client-id": client_id, "access-token": token},
        payload={
            "UnderlyingScrip": sec_id,
            "UnderlyingSeg": seg,
            "Expiry": expiry.isoformat(),
        },
        timeout=timeout,
    )
    spot, rows = parse_dhan_option_chain(raw)
    if spot <= 0 or not rows:
        raise RuntimeError("Dhan option chain response returned empty spot or strikes.")
    return analyze_options_chain(
        underlying=key,
        spot_price=spot,
        rows=rows,
        expiry=expiry,
    )


def supported_option_chain_feeds() -> list[dict[str, object]]:
    """Return broker option-chain feed readiness specs."""
    return [
        {
            "broker_id": "dhan",
            "name": "Dhan HQ v2 Option Chain",
            "live_fetcher": True,
            "env_vars": ["DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN"],
            "underlyings": sorted(DHAN_UNDERLYING_IDS),
        },
        {
            "broker_id": "zerodha",
            "name": "Zerodha Kite Connect",
            "live_fetcher": False,
            "env_vars": ["KITE_API_KEY", "KITE_ACCESS_TOKEN"],
            "note": "Requires Kite NFO instrument master + quote polling",
        },
        {
            "broker_id": "fyers",
            "name": "Fyers API v3",
            "live_fetcher": False,
            "env_vars": ["FYERS_APP_ID", "FYERS_ACCESS_TOKEN"],
            "note": "Use Fyers optionchain endpoint with local app token",
        },
    ]
