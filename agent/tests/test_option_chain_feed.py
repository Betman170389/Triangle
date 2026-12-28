"""Unit tests for Triangle's live NFO option chain feed parser and specs."""

from __future__ import annotations

from datetime import date

import pytest

from src.brokers.india_broker import BrokerSafetyError
from src.brokers.option_chain_feed import (
    fetch_option_chain_dhan,
    parse_dhan_option_chain,
    supported_option_chain_feeds,
)


def test_parse_dhan_option_chain() -> None:
    sample = {
        "data": {
            "last_price": 25010.0,
            "oc": {
                "25000.000000": {
                    "ce": {"oi": 600000, "volume": 40000, "last_price": 130.0},
                    "pe": {"oi": 650000, "volume": 42000, "last_price": 120.0},
                },
                "25100.000000": {
                    "ce": {"oi": 700000, "volume": 30000, "last_price": 80.0},
                    "pe": {"oi": 200000, "volume": 12000, "last_price": 175.0},
                },
            },
        }
    }
    spot, rows = parse_dhan_option_chain(sample)
    assert spot == 25010.0
    assert len(rows) == 2
    assert rows[0].strike == 25000.0
    assert rows[0].call_oi == 600000
    assert rows[1].put_ltp == 175.0


def test_fetch_option_chain_requires_credentials() -> None:
    with pytest.raises(BrokerSafetyError, match="Missing DHAN_CLIENT_ID"):
        fetch_option_chain_dhan("NIFTY", date(2026, 12, 31), env={})


def test_supported_option_chain_feeds() -> None:
    feeds = supported_option_chain_feeds()
    ids = {f["broker_id"] for f in feeds}
    assert {"dhan", "zerodha", "fyers"}.issubset(ids)
