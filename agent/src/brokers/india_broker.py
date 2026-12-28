"""Unified Indian broker interface, specs, and safe paper-trading engine.

Supports configuring Indian brokers (Zerodha Kite Connect, Dhan HQ, Fyers,
Angel One SmartAPI) while keeping **Paper Trading** as the safe default with
hard risk rails:
  - Global kill switch
  - Per-order INR value cap
  - IST market-hours check (with optional override for simulation/testing)
  - Statutory charge deduction on every fill
  - Immutable reasoning audit trail
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal, Optional

from backtest.engines.india_fno import FNOCostSchedule, calculate_fno_charges
from src.india_calendar import IST, is_market_open_ist
from src.india_config import SUPPORTED_EXCHANGES

ProductType = Literal["CNC", "MIS", "NRML"]
SegmentType = Literal["EQ", "FUT", "OPT"]
SideType = Literal["BUY", "SELL"]


class BrokerSafetyError(RuntimeError):
    """Raised when an order violates Triangle's safety or risk controls."""


@dataclass(frozen=True)
class BrokerSpec:
    """Configuration descriptor for an Indian broker connector."""

    id: str
    name: str
    segments: tuple[str, ...]
    env_vars: tuple[str, ...]
    docs_url: str
    live_supported: bool = False


SUPPORTED_BROKERS: dict[str, BrokerSpec] = {
    "paper": BrokerSpec(
        id="paper",
        name="Triangle Paper Broker (Simulated)",
        segments=("NSE", "BSE", "NFO"),
        env_vars=(),
        docs_url="",
        live_supported=False,
    ),
    "zerodha": BrokerSpec(
        id="zerodha",
        name="Zerodha Kite Connect",
        segments=("NSE", "BSE", "NFO"),
        env_vars=("KITE_API_KEY", "KITE_API_SECRET", "KITE_ACCESS_TOKEN"),
        docs_url="https://kite.trade/docs/connect/v3/",
        live_supported=False,
    ),
    "dhan": BrokerSpec(
        id="dhan",
        name="Dhan HQ",
        segments=("NSE", "BSE", "NFO"),
        env_vars=("DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN"),
        docs_url="https://dhanhq.co/docs/v2/",
        live_supported=False,
    ),
    "fyers": BrokerSpec(
        id="fyers",
        name="Fyers API v3",
        segments=("NSE", "BSE", "NFO"),
        env_vars=("FYERS_APP_ID", "FYERS_SECRET_KEY", "FYERS_ACCESS_TOKEN"),
        docs_url="https://myapi.fyers.in/docsv3",
        live_supported=False,
    ),
    "angelone": BrokerSpec(
        id="angelone",
        name="Angel One SmartAPI",
        segments=("NSE", "BSE", "NFO"),
        env_vars=("ANGEL_API_KEY", "ANGEL_CLIENT_ID", "ANGEL_TOTP_SECRET"),
        docs_url="https://smartapi.angelbroking.com/docs",
        live_supported=False,
    ),
}


def list_supported_brokers() -> list[dict[str, object]]:
    """Return JSON-serializable specs for all supported Indian brokers."""
    return [
        {
            "id": spec.id,
            "name": spec.name,
            "segments": list(spec.segments),
            "env_vars": list(spec.env_vars),
            "docs_url": spec.docs_url,
            "live_supported": spec.live_supported,
        }
        for spec in SUPPORTED_BROKERS.values()
    ]


@dataclass
class BrokerRiskConfig:
    """Hard risk guardrails enforced before any order is accepted."""

    max_order_value_inr: float = 500_000.0
    require_market_hours: bool = True
    allow_live_orders: bool = False
    kill_switch_engaged: bool = False


@dataclass(frozen=True)
class OrderRequest:
    """Normalized order intent for NSE, BSE, or NFO."""

    symbol: str
    exchange: str
    segment: SegmentType
    side: SideType
    quantity: int
    price: float
    product: ProductType = "CNC"
    reasoning: str = ""


@dataclass(frozen=True)
class OrderFill:
    """Executed fill record including itemized total INR charges."""

    order_id: str
    symbol: str
    exchange: str
    segment: SegmentType
    side: SideType
    quantity: int
    price: float
    gross_value: float
    charges: float
    net_cash_delta: float
    timestamp_ist: str
    product: ProductType
    reasoning: str


@dataclass
class Position:
    """Net open position tracked by the paper broker."""

    symbol: str
    exchange: str
    segment: SegmentType
    quantity: int = 0
    avg_price: float = 0.0
    realized_pnl: float = 0.0


@dataclass(frozen=True)
class AuditEntry:
    """Immutable audit record for every accepted or rejected order."""

    timestamp_ist: str
    status: Literal["FILLED", "REJECTED"]
    symbol: str
    side: str
    quantity: int
    price: float
    reason: str
    order_id: Optional[str] = None


def _estimate_equity_charges(side: SideType, turnover: float, product: ProductType) -> float:
    """Approximate Indian equity charges (discount-broker defaults)."""
    if turnover <= 0:
        return 0.0
    brokerage = 0.0 if product == "CNC" else min(20.0, turnover * 0.0003)
    stt = turnover * (0.001 if product == "CNC" else (0.00025 if side == "SELL" else 0.0))
    exchange_txn = turnover * 0.0000297
    sebi_fee = turnover * 0.000001
    stamp_duty = turnover * (0.00015 if (product == "CNC" and side == "BUY") else (0.00003 if side == "BUY" else 0.0))
    gst = (brokerage + exchange_txn + sebi_fee) * 0.18
    return round(brokerage + stt + exchange_txn + sebi_fee + stamp_duty + gst, 2)


class PaperIndiaBroker:
    """Safe, local paper-trading broker for Indian equities and F&O."""

    def __init__(
        self,
        initial_cash_inr: float = 1_000_000.0,
        risk_config: Optional[BrokerRiskConfig] = None,
        fno_schedule: Optional[FNOCostSchedule] = None,
    ) -> None:
        if initial_cash_inr < 0:
            raise ValueError("initial_cash_inr must be non-negative")
        self.cash_inr: float = float(initial_cash_inr)
        self.risk: BrokerRiskConfig = risk_config or BrokerRiskConfig()
        self.fno_schedule: FNOCostSchedule = fno_schedule or FNOCostSchedule()
        self.positions: dict[str, Position] = {}
        self.fills: list[OrderFill] = []
        self.audit_log: list[AuditEntry] = []

    def engage_kill_switch(self, reason: str = "Manual halt") -> None:
        """Immediately block all subsequent orders."""
        self.risk.kill_switch_engaged = True
        self.audit_log.append(
            AuditEntry(
                timestamp_ist=datetime.now(tz=IST).isoformat(),
                status="REJECTED",
                symbol="*",
                side="HALT",
                quantity=0,
                price=0.0,
                reason=f"Kill switch engaged: {reason}",
            )
        )

    def reset_kill_switch(self) -> None:
        """Re-enable paper orders after review."""
        self.risk.kill_switch_engaged = False

    def _reject(self, order: OrderRequest, now_iso: str, reason: str) -> None:
        self.audit_log.append(
            AuditEntry(
                timestamp_ist=now_iso,
                status="REJECTED",
                symbol=order.symbol,
                side=order.side,
                quantity=order.quantity,
                price=order.price,
                reason=reason,
            )
        )
        raise BrokerSafetyError(reason)

    def place_order(
        self,
        order: OrderRequest,
        *,
        timestamp: Optional[datetime] = None,
    ) -> OrderFill:
        """Validate safety rails, deduct statutory charges, and fill the order."""
        now_dt = datetime.now(tz=IST) if timestamp is None else timestamp
        if now_dt.tzinfo is None:
            now_dt = now_dt.replace(tzinfo=IST)
        else:
            now_dt = now_dt.astimezone(IST)
        now_iso = now_dt.isoformat()

        if self.risk.kill_switch_engaged:
            self._reject(order, now_iso, "Kill switch is engaged; orders are halted.")

        ex = order.exchange.strip().upper()
        if ex not in SUPPORTED_EXCHANGES:
            self._reject(order, now_iso, f"Unsupported Indian exchange: {order.exchange!r}")

        if order.quantity <= 0 or order.price <= 0:
            self._reject(order, now_iso, "Order quantity and price must be positive.")

        if self.risk.require_market_hours and not is_market_open_ist(now_dt):
            self._reject(order, now_iso, "Order blocked: Indian market is currently closed (IST).")

        gross = round(order.price * order.quantity, 2)
        if gross > self.risk.max_order_value_inr:
            self._reject(
                order,
                now_iso,
                f"Order value ₹{gross:,.2f} exceeds max cap ₹{self.risk.max_order_value_inr:,.2f}.",
            )

        if order.segment == "EQ":
            charges = _estimate_equity_charges(order.side, gross, order.product)
        else:
            breakdown = calculate_fno_charges(
                instrument=order.segment,
                side=order.side,
                price=order.price,
                quantity=order.quantity,
                schedule=self.fno_schedule,
            )
            charges = round(breakdown.total, 2)

        if order.side == "BUY":
            required = round(gross + charges, 2)
            if required > self.cash_inr:
                self._reject(
                    order,
                    now_iso,
                    f"Insufficient cash: required ₹{required:,.2f}, available ₹{self.cash_inr:,.2f}.",
                )
            net_delta = -required
        else:
            net_delta = round(gross - charges, 2)

        self.cash_inr = round(self.cash_inr + net_delta, 2)
        self._update_position(order, charges)

        order_id = f"TRI-{uuid.uuid4().hex[:10].upper()}"
        fill = OrderFill(
            order_id=order_id,
            symbol=order.symbol.strip().upper(),
            exchange=ex,
            segment=order.segment,
            side=order.side,
            quantity=order.quantity,
            price=order.price,
            gross_value=gross,
            charges=charges,
            net_cash_delta=net_delta,
            timestamp_ist=now_iso,
            product=order.product,
            reasoning=order.reasoning,
        )
        self.fills.append(fill)
        self.audit_log.append(
            AuditEntry(
                timestamp_ist=now_iso,
                status="FILLED",
                symbol=fill.symbol,
                side=fill.side,
                quantity=fill.quantity,
                price=fill.price,
                reason=order.reasoning or "Paper fill",
                order_id=order_id,
            )
        )
        return fill

    def _update_position(self, order: OrderRequest, charges: float) -> None:
        sym = order.symbol.strip().upper()
        pos = self.positions.get(sym)
        if pos is None:
            pos = Position(symbol=sym, exchange=order.exchange.upper(), segment=order.segment)
            self.positions[sym] = pos

        signed_qty = order.quantity if order.side == "BUY" else -order.quantity
        prev_qty = pos.quantity

        if prev_qty == 0 or (prev_qty > 0 and signed_qty > 0) or (prev_qty < 0 and signed_qty < 0):
            total_qty = prev_qty + signed_qty
            pos.avg_price = (
                (abs(prev_qty) * pos.avg_price + abs(signed_qty) * order.price) / abs(total_qty)
            )
            pos.quantity = total_qty
        else:
            closing_qty = min(abs(prev_qty), abs(signed_qty))
            direction = 1 if prev_qty > 0 else -1
            pos.realized_pnl += direction * closing_qty * (order.price - pos.avg_price) - charges
            new_qty = prev_qty + signed_qty
            pos.quantity = new_qty
            if new_qty == 0:
                pos.avg_price = 0.0
            elif (new_qty > 0) != (prev_qty > 0):
                pos.avg_price = order.price
