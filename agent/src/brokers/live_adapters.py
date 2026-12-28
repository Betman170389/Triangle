"""Live Indian broker REST adapters (Zerodha Kite, Dhan HQ, Fyers v3, Angel One).

All live adapters use the Python standard library (zero extra dependencies)
and enforce Triangle's hard safety gates before making ANY network request:
  1. ``risk.allow_live_orders`` must be explicitly set to ``True``.
  2. ``risk.kill_switch_engaged`` must be ``False``.
  3. Order value must not exceed ``risk.max_order_value_inr``.
  4. IST market hours must be open when ``risk.require_market_hours=True``.
  5. All required broker API environment variables must be present.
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


def _post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout: float = 10.0,
) -> dict[str, Any]:
    """Send a JSON POST request using stdlib urllib."""
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Broker HTTP {exc.code}: {detail}") from exc


class BaseLiveIndiaBroker(ABC):
    """Base class enforcing Triangle's live-trading safety rails."""

    broker_id: str
    required_env_vars: tuple[str, ...]
    order_url: str

    def __init__(
        self,
        risk_config: Optional[BrokerRiskConfig] = None,
        env: Optional[Mapping[str, str]] = None,
    ) -> None:
        self.risk = risk_config or BrokerRiskConfig()
        self._env = os.environ if env is None else env

    def _credential(self, name: str) -> str:
        val = self._env.get(name, "").strip()
        if not val:
            raise BrokerSafetyError(
                f"Missing required credential {name!r} for {self.broker_id}."
            )
        return val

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
        for var in self.required_env_vars:
            self._credential(var)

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
        """Validate safety rails and dispatch the order to the broker REST API."""
        self.validate_safety(order, timestamp=timestamp)
        payload, headers = self.build_request(order)
        return _post_json(self.order_url, payload, headers, timeout=timeout)


class ZerodhaKiteAdapter(BaseLiveIndiaBroker):
    """Zerodha Kite Connect v3 regular order adapter."""

    broker_id = "zerodha"
    required_env_vars = ("KITE_API_KEY", "KITE_ACCESS_TOKEN")
    order_url = "https://api.kite.trade/orders/regular"

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        api_key = self._credential("KITE_API_KEY")
        token = self._credential("KITE_ACCESS_TOKEN")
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
        headers = {
            "X-Kite-Version": "3",
            "Authorization": f"token {api_key}:{token}",
        }
        return payload, headers


class DhanHQAdapter(BaseLiveIndiaBroker):
    """Dhan HQ v2 order placement adapter."""

    broker_id = "dhan"
    required_env_vars = ("DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN")
    order_url = "https://api.dhan.co/v2/orders"

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        client_id = self._credential("DHAN_CLIENT_ID")
        token = self._credential("DHAN_ACCESS_TOKEN")
        ex_map = {"NSE": "NSE_EQ", "BSE": "BSE_EQ", "NFO": "NSE_FNO"}
        payload = {
            "dhanClientId": client_id,
            "transactionType": order.side,
            "exchangeSegment": ex_map[order.exchange.upper()],
            "productType": "INTRADAY" if order.product == "MIS" else order.product,
            "orderType": "LIMIT",
            "validity": "DAY",
            "securityId": order.symbol.upper().removesuffix(".NS").removesuffix(".BO"),
            "quantity": order.quantity,
            "price": order.price,
        }
        headers = {"access-token": token}
        return payload, headers


class FyersAdapter(BaseLiveIndiaBroker):
    """Fyers API v3 synchronous order adapter."""

    broker_id = "fyers"
    required_env_vars = ("FYERS_APP_ID", "FYERS_ACCESS_TOKEN")
    order_url = "https://api-t1.fyers.in/api/v3/orders/sync"

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        app_id = self._credential("FYERS_APP_ID")
        token = self._credential("FYERS_ACCESS_TOKEN")
        bare = order.symbol.upper().removesuffix(".NS").removesuffix(".BO")
        fyers_symbol = f"{order.exchange.upper()}:{bare}-EQ" if order.segment == "EQ" else f"{order.exchange.upper()}:{bare}"
        payload = {
            "symbol": fyers_symbol,
            "qty": order.quantity,
            "type": 1,  # Limit order
            "side": 1 if order.side == "BUY" else -1,
            "productType": "INTRADAY" if order.product == "MIS" else order.product,
            "limitPrice": order.price,
            "validity": "DAY",
        }
        headers = {"Authorization": f"{app_id}:{token}"}
        return payload, headers


class AngelOneAdapter(BaseLiveIndiaBroker):
    """Angel One SmartAPI order placement adapter."""

    broker_id = "angelone"
    required_env_vars = ("ANGEL_API_KEY", "ANGEL_JWT_TOKEN")
    order_url = "https://apiconnect.angelbroking.com/rest/secure/angelbroking/order/v1/placeOrder"

    def build_request(self, order: OrderRequest) -> tuple[dict[str, Any], dict[str, str]]:
        api_key = self._credential("ANGEL_API_KEY")
        jwt = self._credential("ANGEL_JWT_TOKEN")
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
        headers = {
            "X-PrivateKey": api_key,
            "Authorization": f"Bearer {jwt}",
        }
        return payload, headers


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
