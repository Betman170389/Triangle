"""Regression tests for Triangle FastAPI route schema validation and coverage."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api import triangle_routes


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("TRIANGLE_AUTH_ENABLED", "false")
    triangle_routes.reset_rate_limiter()
    app = FastAPI()
    app.include_router(triangle_routes.router)
    return TestClient(app)


def test_all_expected_routes_registered(client: TestClient) -> None:
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    paths = set(resp.json()["paths"].keys())
    expected = {
        "/api/triangle/healthz",
        "/api/triangle/defaults",
        "/api/triangle/symbol",
        "/api/triangle/market-status",
        "/api/triangle/expiry",
        "/api/triangle/fno-charges",
        "/api/triangle/margin",
        "/api/triangle/options-analytics",
        "/api/triangle/brokers",
        "/api/triangle/registry",
        "/api/triangle/fno-universe",
        "/api/triangle/option-chain-feeds",
    }
    assert expected.issubset(paths)


def test_healthz_returns_ok(client: TestClient) -> None:
    resp = client.get("/api/triangle/healthz")
    assert resp.status_code == 200


def test_symbol_rejects_invalid_and_empty(client: TestClient) -> None:
    ok = client.get("/api/triangle/symbol", params={"symbol": "HDFCBANK", "exchange": "NSE"})
    assert ok.status_code == 200
    assert ok.json()["normalized"] == "HDFCBANK.NS"

    bad = client.get("/api/triangle/symbol", params={"symbol": "!!!@@@", "exchange": "NSE"})
    assert bad.status_code == 400

    empty = client.get("/api/triangle/symbol", params={"symbol": "", "exchange": "NSE"})
    assert empty.status_code == 422


def test_fno_charges_rejects_negative_zero_and_unknown_fields(client: TestClient) -> None:
    valid = client.post(
        "/api/triangle/fno-charges",
        json={"instrument": "OPT", "side": "BUY", "price": 100, "quantity": 75},
    )
    assert valid.status_code == 200
    assert valid.json()["total_formatted"] == "₹26.94"

    neg = client.post(
        "/api/triangle/fno-charges",
        json={"instrument": "OPT", "side": "SELL", "price": -100, "quantity": 75},
    )
    assert neg.status_code == 422

    extra = client.post(
        "/api/triangle/fno-charges",
        json={"instrument": "OPT", "side": "BUY", "price": 100, "quantity": 75, "bogus": 1},
    )
    assert extra.status_code == 422


def test_options_analytics_forbids_unknown_keys_and_enforces_max_rows(client: TestClient) -> None:
    # BUG-03 regression: ce_oi/pe_oi must return 422, NOT 200 with zero OI
    unknown_keys = client.post(
        "/api/triangle/options-analytics",
        json={
            "underlying": "NIFTY",
            "spot_price": 24500,
            "rows": [{"strike": 24000, "ce_oi": 1000, "pe_oi": 1000}],
        },
    )
    assert unknown_keys.status_code == 422

    too_many = client.post(
        "/api/triangle/options-analytics",
        json={
            "underlying": "NIFTY",
            "spot_price": 24500,
            "rows": [{"strike": 24000 + i * 50, "call_oi": 1000, "put_oi": 1000} for i in range(501)],
        },
    )
    assert too_many.status_code == 422

    valid = client.post(
        "/api/triangle/options-analytics",
        json={
            "underlying": "NIFTY",
            "spot_price": 24500,
            "rows": [{"strike": 24500, "call_oi": 10000, "put_oi": 12000, "call_ltp": 120, "put_ltp": 110}],
        },
    )
    assert valid.status_code == 200
    assert valid.json()["total_call_oi"] == 10000
    assert valid.json()["total_put_oi"] == 12000
