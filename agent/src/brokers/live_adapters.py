"""Live Indian broker REST adapters (Zerodha Kite, Dhan HQ, Fyers v3, Angel One).

All live adapters use the Python standard library (zero extra dependencies)
and enforce Triangle's hard safety gates before making ANY network request:
  1. ``risk.allow_live_orders`` must be explicitly set to ``True``.
  2. ``risk.kill_switch_engaged`` must be ``False``.
  3. Order value must not exceed ``risk.max_order_value_inr``.
  4. IST market hours must be open when ``risk.require_market_hours=True``.
  5. All required broker API environment variables must be present.
  6. ``client_order_id`` idempotency prevents duplicate order submission.

Supports order placement, cancellation, order-book fetch, positions, and funds.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Mapping, Optional

from src.brokers.india_broker import (
    BrokerRiskConfig,
    BrokerSafetyError,
    OrderRequest,
)
from src.india_calendar import IST, is_market_open_ist
from src.india_config import SUPPORTED_EXCHANGES


def _request_json(
    method: str,
    url: str,
    headers: dict[str, str],
    payload: Optional[dict[str, Any]] = None,
    timeout: float = 10.0,
) -> dict[str, Any]:
    """Send a JSON HTTP request using stdlib urllib."""
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", **headers},
        method=method.upper(),
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Broker HTTP {exc.code}: {detail}") from exc


class BaseLiveIndiaBroker(ABC):
    """Base class enforcing Triangle's live-trading safety rails & lifecycle."""

    broker_id: str
    required_env_vars: tuple[str, ...]
    order_url: str
    cancel_url_template: str
    order_book_url: str
    positions_url: str
    funds_url: str

    def __init__(
        self,
        risk_config: Optional[BrokerRiskConfig] = None,
        env: Optional[Mapping[str, str]] = None,
    ) -> None:
        self.risk = risk_config or BrokerRiskConfig()
        self._env = os.environ if env is None else env
        self._seen_client_ids: set[str] = set()

    def _credential(self, name: str) -> str:
        val = self._env.get(name, "").strip()
        if not val:
            raise BrokerSafetyError(
                f"Missing required credential {name!r} for {self.broker_id}."
            )
        return val

    def _require_credentials(self) -> None:
        for var in self.required_env_vars:
            self._credential(var)

    @abstractmethod
    def auth_headers(self) -> dict[str, str]:
        """Return broker-specific HTTP auth headers."""

    def validate_safety(
        self,
        order: OrderRequest,
        *,
        timestamp: Optional[datetime] = None,
    ) -> None:
        """Enforce every safety rail before any HTTP call is constructed."""
        if not self.risk.allow_live_orders:
            raise BrokerSafetyError(
                "Live orders are disabled. Set allow_live_orders=True explicitly to place real orders."
            )
        if self.risk.kill_switch_engaged:
            raise BrokerSafetyError("Kill switch is engaged; live orders are halted.")
        if order.client_order_id and order.client_order_id in self._seen_client_ids:
            raise BrokerSafetyError(
                f"Duplicate client_order_id rejected: {order.client_order_id!r}"
            )
        if order.exchange.strip().upper() not in SUPPORTED_EXCHANGES:
            raise BrokerSafetyError(f"Unsupported exchange: {order.exchange!r}")
        if order.quantity <= 0 or order.price <= 0:
            raise BrokerSafetyError("Order quantity and price must be positive.")
        gross = order.quantity * order.price
        if gross > self.risk.max_order_value_inr:
            raise BrokerSafetyError(
                f"Order value ₹{gross:,.2f} exceeds max cap ₹{self.risk.max_order_value_inr:,.2f}."
            )
        now_dt = datetime.now(tz=IST) if timestamp is None else timestamp
        if self.risk.require_market_hours and not is_market_open_ist(now_dt):
            raise BrokerSafetyError("Order blocked: Indian market is closed (IST).")
        self._require_credentials()

    @abstractmethod
    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        """Build broker-specific JSON payload and HTTP auth headers."""

    def place_order(
        self,
        order: OrderRequest,
        *,
        timestamp: Optional[datetime] = None,
        timeout: float = 10.0,
    ) -> dict[str, Any]:
        """Validate safety rails, record idempotency key, and dispatch order."""
        self.validate_safety(order, timestamp=timestamp)
        payload, headers = self.build_request(order)
        resp = _request_json("POST", self.order_url, headers, payload, timeout=timeout)
        if order.client_order_id:
            self._seen_client_ids.add(order.client_order_id)
        return resp

    def cancel_order(self, order_id: str, *, timeout: float = 10.0) -> dict[str, Any]:
        """Cancel an open broker order (requires ``allow_live_orders=True``)."""
        if not self.risk.allow_live_orders:
            raise BrokerSafetyError("Live order actions are disabled (allow_live_orders=False).")
        self._require_credentials()
        url = self.cancel_url_template.format(order_id=order_id)
        return _request_json("DELETE", url, self.auth_headers(), timeout=timeout)

    def get_order_book(self, *, timeout: float = 10.0) -> dict[str, Any]:
        """Fetch today's order book from the broker."""
        self._require_credentials()
        return _request_json("GET", self.order_book_url, self.auth_headers(), timeout=timeout)

    def get_positions(self, *, timeout: float = 10.0) -> dict[str, Any]:
        """Fetch current positions from the broker."""
        self._require_credentials()
        return _request_json("GET", self.positions_url, self.auth_headers(), timeout=timeout)

    def get_funds(self, *, timeout: float = 10.0) -> dict[str, Any]:
        """Fetch available funds / margins from the broker."""
        self._require_credentials()
        return _request_json("GET", self.funds_url, self.auth_headers(), timeout=timeout)


class ZerodhaKiteAdapter(BaseLiveIndiaBroker):
    """Zerodha Kite Connect v3 adapter."""

    broker_id = "zerodha"
    required_env_vars = ("KITE_API_KEY", "KITE_ACCESS_TOKEN")
    order_url = "https://api.kite.trade/orders/regular"
    cancel_url_template = "https://api.kite.trade/orders/regular/{order_id}"
    order_book_url = "https://api.kite.trade/orders"
    positions_url = "https://api.kite.trade/portfolio/positions"
    funds_url = "https://api.kite.trade/user/margins"

    def auth_headers(self) -> dict[str, str]:
        return {
            "X-Kite-Version": "3",
            "Authorization": f"token {self._credential('KITE_API_KEY')}:{self._credential('KITE_ACCESS_TOKEN')}",
        }

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        payload = {
            "exchange": order.exchange.upper(),
            "tradingsymbol": order.symbol.upper().removesuffix(".NS").removesuffix(".BO"),
            "transaction_type": order.side,
            "quantity": order.quantity,
            "order_type": "LIMIT",
            "price": order.price,
            "product": order.product,
            "validity": "DAY",
        }
        return payload, self.auth_headers()


class DhanHQAdapter(BaseLiveIndiaBroker):
    """Dhan HQ v2 adapter."""

    broker_id = "dhan"
    required_env_vars = ("DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN")
    order_url = "https://api.dhan.co/v2/orders"
    cancel_url_template = "https://api.dhan.co/v2/orders/{order_id}"
    order_book_url = "https://api.dhan.co/v2/orders"
    positions_url = "https://api.dhan.co/v2/positions"
    funds_url = "https://api.dhan.co/v2/fundlimit"

    def auth_headers(self) -> dict[str, str]:
        return {"access-token": self._credential("DHAN_ACCESS_TOKEN")}

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        ex_map = {"NSE": "NSE_EQ", "BSE": "BSE_EQ", "NFO": "NSE_FNO"}
        payload = {
            "dhanClientId": self._credential("DHAN_CLIENT_ID"),
            "transactionType": order.side,
            "exchangeSegment": ex_map[order.exchange.upper()],
            "productType": "INTRADAY" if order.product == "MIS" else order.product,
            "orderType": "LIMIT",
            "validity": "DAY",
            "securityId": order.symbol.upper().removesuffix(".NS").removesuffix(".BO"),
            "quantity": order.quantity,
            "price": order.price,
        }
        return payload, self.auth_headers()


class FyersAdapter(BaseLiveIndiaBroker):
    """Fyers API v3 adapter."""

    broker_id = "fyers"
    required_env_vars = ("FYERS_APP_ID", "FYERS_ACCESS_TOKEN")
    order_url = "https://api-t1.fyers.in/api/v3/orders/sync"
    cancel_url_template = "https://api-t1.fyers.in/api/v3/orders/sync?id={order_id}"
    order_book_url = "https://api-t1.fyers.in/api/v3/orders"
    positions_url = "https://api-t1.fyers.in/api/v3/positions"
    funds_url = "https://api-t1.fyers.in/api/v3/funds"

    def auth_headers(self) -> dict[str, str]:
        return {"Authorization": f"{self._credential('FYERS_APP_ID')}:{self._credential('FYERS_ACCESS_TOKEN')}"}

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        bare = order.symbol.upper().removesuffix(".NS").removesuffix(".BO")
        fyers_symbol = f"{order.exchange.upper()}:{bare}-EQ" if order.segment == "EQ" else f"{order.exchange.upper()}:{bare}"
        payload = {
            "symbol": fyers_symbol,
            "qty": order.quantity,
            "type": 1,
            "side": 1 if order.side == "BUY" else -1,
            "productType": "INTRADAY" if order.product == "MIS" else order.product,
            "limitPrice": order.price,
            "validity": "DAY",
        }
        return payload, self.auth_headers()


class AngelOneAdapter(BaseLiveIndiaBroker):
    """Angel One SmartAPI adapter."""

    broker_id = "angelone"
    required_env_vars = ("ANGEL_API_KEY", "ANGEL_JWT_TOKEN")
    order_url = "https://apiconnect.angelbroking.com/rest/secure/angelbroking/order/v1/placeOrder"
    cancel_url_template = "https://apiconnect.angelbroking.com/rest/secure/angelbroking/order/v1/cancelOrder/{order_id}"
    order_book_url = "https://apiconnect.angelbroking.com/rest/secure/angelbroking/order/v1/getOrderBook"
    positions_url = "https://apiconnect.angelbroking.com/rest/secure/angelbroking/order/v1/getPosition"
    funds_url = "https://apiconnect.angelbroking.com/rest/secure/angelbroking/user/v1/getRMS"

    def auth_headers(self) -> dict[str, str]:
        return {
            "X-PrivateKey": self._credential("ANGEL_API_KEY"),
            "Authorization": f"Bearer {self._credential('ANGEL_JWT_TOKEN')}",
        }

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        bare = order.symbol.upper().removesuffix(".NS").removesuffix(".BO")
        payload = {
            "variety": "NORMAL",
            "tradingsymbol": f"{bare}-EQ" if order.segment == "EQ" else bare,
            "transactiontype": order.side,
            "exchange": order.exchange.upper(),
            "ordertype": "LIMIT",
            "producttype": "DELIVERY" if order.product == "CNC" else ("INTRADAY" if order.product == "MIS" else "CARRYFORWARD"),
            "duration": "DAY",
            "price": str(order.price),
            "quantity": str(order.quantity),
        }
        return payload, self.auth_headers()


_ADAPTER_MAP: dict[str, type[BaseLiveIndiaBroker]] = {
    "zerodha": ZerodhaKiteAdapter,
    "dhan": DhanHQAdapter,
    "fyers": FyersAdapter,
    "angelone": AngelOneAdapter,
}


def get_live_broker_adapter(
    broker_id: str,
    *,
    risk_config: Optional[BrokerRiskConfig] = None,
    env: Optional[Mapping[str, str]] = None,
) -> BaseLiveIndiaBroker:
    """Instantiate a live Indian broker adapter by ID."""
    key = broker_id.strip().lower()
    if key not in _ADAPTER_MAP:
        raise ValueError(
            f"Unsupported live broker {broker_id!r}; expected one of {sorted(_ADAPTER_MAP)}"
        )
    return _ADAPTER_MAP[key](risk_config=risk_config, env=env)
