"""Unit tests for Triangle's Indian broker specs and safe PaperIndiaBroker."""

from __future__ import annotations

from datetime import datetime

import pytest

from src.brokers.india_broker import (
    BrokerRiskConfig,
    BrokerSafetyError,
    OrderRequest,
    PaperIndiaBroker,
    list_supported_brokers,
)
from src.india_calendar import IST

MARKET_TIME = datetime(2026, 12, 28, 10, 30, tzinfo=IST)  # Monday 10:30 IST
CLOSED_TIME = datetime(2026, 12, 28, 20, 0, tzinfo=IST)   # Monday 20:00 IST


def test_supported_brokers_list() -> None:
    brokers = list_supported_brokers()
    ids = {b["id"] for b in brokers}
    assert {"paper", "zerodha", "dhan", "fyers", "angelone"}.issubset(ids)
    by_id = {b["id"]: b for b in brokers}
    assert by_id["paper"]["live_supported"] is False
    assert all(by_id[k]["live_supported"] is True for k in ("zerodha", "dhan", "fyers", "angelone"))


def test_paper_equity_buy_sell_roundtrip() -> None:
    broker = PaperIndiaBroker(initial_cash_inr=500_000.0)
    buy_fill = broker.place_order(
        OrderRequest(
            symbol="RELIANCE.NS",
            exchange="NSE",
            segment="EQ",
            side="BUY",
            quantity=10,
            price=2500.0,
            product="CNC",
            reasoning="EMA breakout",
        ),
        timestamp=MARKET_TIME,
    )
    assert buy_fill.gross_value == 25_000.0
    assert buy_fill.charges > 0
    assert broker.positions["RELIANCE.NS"].quantity == 10
    assert broker.cash_inr < 475_000.0

    sell_fill = broker.place_order(
        OrderRequest(
            symbol="RELIANCE.NS",
            exchange="NSE",
            segment="EQ",
            side="SELL",
            quantity=10,
            price=2600.0,
            product="CNC",
            reasoning="Target hit",
        ),
        timestamp=MARKET_TIME,
    )
    assert sell_fill.gross_value == 26_000.0
    assert broker.positions["RELIANCE.NS"].quantity == 0
    assert broker.positions["RELIANCE.NS"].realized_pnl > 0
    assert len(broker.audit_log) == 2


def test_paper_fno_charges_deducted() -> None:
    broker = PaperIndiaBroker(
        initial_cash_inr=2_500_000.0,
        risk_config=BrokerRiskConfig(max_order_value_inr=2_000_000.0),
    )
    fill = broker.place_order(
        OrderRequest(
            symbol="NIFTY26DECFUT",
            exchange="NFO",
            segment="FUT",
            side="BUY",
            quantity=75,
            price=25_000.0,
            product="NRML",
        ),
        timestamp=MARKET_TIME,
    )
    assert fill.charges > 20.0
    assert len(broker.fills) == 1


def test_safety_rails_block_unsafe_orders() -> None:
    broker = PaperIndiaBroker(
        initial_cash_inr=100_000.0,
        risk_config=BrokerRiskConfig(max_order_value_inr=50_000.0),
    )

    # Market closed
    with pytest.raises(BrokerSafetyError, match="closed"):
        broker.place_order(
            OrderRequest(symbol="TCS.NS", exchange="NSE", segment="EQ", side="BUY", quantity=1, price=4000.0),
            timestamp=CLOSED_TIME,
        )

    # Max order value exceeded
    with pytest.raises(BrokerSafetyError, match="exceeds max cap"):
        broker.place_order(
            OrderRequest(symbol="TCS.NS", exchange="NSE", segment="EQ", side="BUY", quantity=20, price=4000.0),
            timestamp=MARKET_TIME,
        )

    # Kill switch
    broker.engage_kill_switch("Test halt")
    with pytest.raises(BrokerSafetyError, match="Kill switch"):
        broker.place_order(
            OrderRequest(symbol="TCS.NS", exchange="NSE", segment="EQ", side="BUY", quantity=1, price=4000.0),
            timestamp=MARKET_TIME,
        )
    broker.reset_kill_switch()
    fill = broker.place_order(
        OrderRequest(symbol="TCS.NS", exchange="NSE", segment="EQ", side="BUY", quantity=1, price=4000.0),
        timestamp=MARKET_TIME,
    )
    assert fill.order_id.startswith("TRI-")
