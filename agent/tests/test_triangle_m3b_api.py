"""Regression tests for M3B Triangle Option Chain status & Paper Trading APIs."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from src.api import triangle_routes
from src.brokers.india_broker import BrokerSafetyError, OrderRequest, PaperIndiaBroker


def test_option_chain_status_honestly_reports_unconfigured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DHAN_CLIENT_ID", raising=False)
    monkeypatch.delenv("DHAN_ACCESS_TOKEN", raising=False)
    status = triangle_routes.get_option_chain_status()
    assert status["status"] == "broker_not_configured"
    assert status["is_live"] is False
    assert status["source"] == "none"


def test_option_chain_status_never_claims_live_without_freshness(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DHAN_CLIENT_ID", "demo-id")
    monkeypatch.setenv("DHAN_ACCESS_TOKEN", "demo-token")
    status = triangle_routes.get_option_chain_status()
    assert status["status"] == "configured"
    assert status["is_live"] is False


def test_paper_order_payload_forbids_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        triangle_routes.PaperOrderPayload(
            symbol="RELIANCE.NS",
            side="BUY",
            quantity=1,
            price=2500.0,
            bogus_field=True,  # type: ignore[call-arg]
        )


def test_paper_broker_preserves_5l_cap_and_sqlite_persistence(tmp_path: Path) -> None:
    db_file = tmp_path / "m3b_paper.db"
    broker = triangle_routes.reset_paper_broker_singleton(db_path=db_file)

    state = triangle_routes._serialize_paper_state(broker)
    assert state["mode"] == "PAPER"
    assert state["simulated"] is True
    assert state["max_order_value_inr"] == 500_000.0

    # Order exceeding default ₹5,00,000 cap must be rejected by backend
    with pytest.raises(BrokerSafetyError):
        broker.place_order(
            OrderRequest(
                symbol="NIFTY26DECFUT",
                exchange="NFO",
                segment="FUT",
                side="BUY",
                quantity=75,
                price=25_000.0,
                product="NRML",
            ),
            timestamp=None,
        )

    # Re-open from SQLite WAL to verify persistence
    reloaded = PaperIndiaBroker(initial_cash_inr=1_000_000.0, db_path=db_file)
    assert len(reloaded.audit_log) >= 1
    assert reloaded.audit_log[-1].status == "REJECTED"
