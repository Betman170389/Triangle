"""Unit tests for Triangle's live Indian broker REST adapters (offline safety checks)."""

from __future__ import annotations

from datetime import datetime

import pytest

from src.brokers.india_broker import BrokerRiskConfig, BrokerSafetyError, OrderRequest
from src.brokers.live_adapters import (
    AngelOneAdapter,
    DhanHQAdapter,
    FyersAdapter,
    ZerodhaKiteAdapter,
    get_live_broker_adapter,
)
from src.india_calendar import IST

MARKET_TIME = datetime(2026, 12, 28, 10, 30, tzinfo=IST)  # Monday 10:30 IST
SAMPLE_ORDER = OrderRequest(
    symbol="RELIANCE.NS",
    exchange="NSE",
    segment="EQ",
    side="BUY",
    quantity=10,
    price=2500.0,
    product="CNC",
)


def test_adapter_factory() -> None:
    assert isinstance(get_live_broker_adapter("zerodha"), ZerodhaKiteAdapter)
    assert isinstance(get_live_broker_adapter("dhan"), DhanHQAdapter)
    assert isinstance(get_live_broker_adapter("fyers"), FyersAdapter)
    assert isinstance(get_live_broker_adapter("angelone"), AngelOneAdapter)
    with pytest.raises(ValueError, match="Unsupported live broker"):
        get_live_broker_adapter("unknown")


def test_live_order_blocked_by_default() -> None:
    adapter = ZerodhaKiteAdapter(env={"KITE_API_KEY": "k", "KITE_ACCESS_TOKEN": "t"})
    with pytest.raises(BrokerSafetyError, match="Live orders are disabled"):
        adapter.validate_safety(SAMPLE_ORDER, timestamp=MARKET_TIME)


def test_build_request_payloads_and_headers() -> None:
    risk = BrokerRiskConfig(allow_live_orders=True, max_order_value_inr=100_000.0)

    kite = ZerodhaKiteAdapter(risk_config=risk, env={"KITE_API_KEY": "k", "KITE_ACCESS_TOKEN": "t"})
    kite.validate_safety(SAMPLE_ORDER, timestamp=MARKET_TIME)
    payload, headers = kite.build_request(SAMPLE_ORDER)
    assert payload["tradingsymbol"] == "RELIANCE"
    assert headers["Authorization"] == "token k:t"

    dhan = DhanHQAdapter(risk_config=risk, env={"DHAN_CLIENT_ID": "cid", "DHAN_ACCESS_TOKEN": "dt"})
    dhan.validate_safety(SAMPLE_ORDER, timestamp=MARKET_TIME)
    d_payload, d_headers = dhan.build_request(SAMPLE_ORDER)
    assert d_payload["exchangeSegment"] == "NSE_EQ"
    assert d_headers["access-token"] == "dt"

    fyers = FyersAdapter(risk_config=risk, env={"FYERS_APP_ID": "app", "FYERS_ACCESS_TOKEN": "ft"})
    fyers.validate_safety(SAMPLE_ORDER, timestamp=MARKET_TIME)
    f_payload, f_headers = fyers.build_request(SAMPLE_ORDER)
    assert f_payload["symbol"] == "NSE:RELIANCE-EQ"
    assert f_headers["Authorization"] == "app:ft"

    angel = AngelOneAdapter(risk_config=risk, env={"ANGEL_API_KEY": "ak", "ANGEL_JWT_TOKEN": "jwt"})
    angel.validate_safety(SAMPLE_ORDER, timestamp=MARKET_TIME)
    a_payload, a_headers = angel.build_request(SAMPLE_ORDER)
    assert a_payload["tradingsymbol"] == "RELIANCE-EQ"
    assert a_headers["X-PrivateKey"] == "ak"


def test_missing_credentials_and_kill_switch() -> None:
    risk = BrokerRiskConfig(allow_live_orders=True)
    kite = ZerodhaKiteAdapter(risk_config=risk, env={})
    with pytest.raises(BrokerSafetyError, match="Missing required credential"):
        kite.validate_safety(SAMPLE_ORDER, timestamp=MARKET_TIME)

    kite_ok = ZerodhaKiteAdapter(
        risk_config=BrokerRiskConfig(allow_live_orders=True, kill_switch_engaged=True),
        env={"KITE_API_KEY": "k", "KITE_ACCESS_TOKEN": "t"},
    )
    with pytest.raises(BrokerSafetyError, match="Kill switch"):
        kite_ok.validate_safety(SAMPLE_ORDER, timestamp=MARKET_TIME)
