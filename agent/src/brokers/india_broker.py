"""Unified Indian broker interface, specs, and persistent paper-trading engine.

Supports configuring Indian brokers (Zerodha Kite Connect, Dhan HQ, Fyers,
Angel One SmartAPI) while keeping **Paper Trading** as the safe default with
hard risk rails:
  - Global kill switch
  - Per-order INR value cap
  - IST market-hours check (with optional override for simulation/testing)
  - Statutory charge deduction on every fill
  - Immutable reasoning audit trail
  - Optional SQLite persistence (survives restarts when ``db_path`` is set)
"""

from __future__ import annotations

import sqlite3
import uuid
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal, Optional, Union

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
        live_supported=True,
    ),
    "dhan": BrokerSpec(
        id="dhan",
        name="Dhan HQ",
        segments=("NSE", "BSE", "NFO"),
        env_vars=("DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN"),
        docs_url="https://dhanhq.co/docs/v2/",
        live_supported=True,
    ),
    "fyers": BrokerSpec(
        id="fyers",
        name="Fyers API v3",
        segments=("NSE", "BSE", "NFO"),
        env_vars=("FYERS_APP_ID", "FYERS_SECRET_KEY", "FYERS_ACCESS_TOKEN"),
        docs_url="https://myapi.fyers.in/docsv3",
        live_supported=True,
    ),
    "angelone": BrokerSpec(
        id="angelone",
        name="Angel One SmartAPI",
        segments=("NSE", "BSE", "NFO"),
        env_vars=("ANGEL_API_KEY", "ANGEL_JWT_TOKEN", "ANGEL_CLIENT_ID"),
        docs_url="https://smartapi.angelbroking.com/docs",
        live_supported=True,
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
    client_order_id: Optional[str] = None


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
    """Safe, local paper-trading broker for Indian equities and F&O.

    When ``db_path`` is supplied, cash balance, open positions, fills,
    idempotency keys, and the immutable audit log persist in SQLite.
    """

    def __init__(
        self,
        initial_cash_inr: float = 1_000_000.0,
        risk_config: Optional[BrokerRiskConfig] = None,
        fno_schedule: Optional[FNOCostSchedule] = None,
        db_path: Optional[Union[str, Path]] = None,
    ) -> None:
        if initial_cash_inr < 0:
            raise ValueError("initial_cash_inr must be non-negative")
        self.cash_inr: float = float(initial_cash_inr)
        self.risk: BrokerRiskConfig = risk_config or BrokerRiskConfig()
        self.fno_schedule: FNOCostSchedule = fno_schedule or FNOCostSchedule()
        self.positions: dict[str, Position] = {}
        self.fills: list[OrderFill] = []
        self.audit_log: list[AuditEntry] = []
        self._seen_client_ids: set[str] = set()
        self.db_path: Optional[Path] = Path(db_path) if db_path is not None else None
        if self.db_path is not None:
            self._init_db()
            self._load_state()

    def _connect(self) -> sqlite3.Connection:
        assert self.db_path is not None
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=30)
        conn.execute("PRAGMA journal_mode=WAL;")
        return conn

    def _init_db(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS paper_account (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    cash_inr REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS paper_positions (
                    symbol TEXT PRIMARY KEY,
                    exchange TEXT NOT NULL,
                    segment TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    avg_price REAL NOT NULL,
                    realized_pnl REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS paper_fills (
                    order_id TEXT PRIMARY KEY,
                    client_order_id TEXT UNIQUE,
                    symbol TEXT NOT NULL,
                    exchange TEXT NOT NULL,
                    segment TEXT NOT NULL,
                    side TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    price REAL NOT NULL,
                    gross_value REAL NOT NULL,
                    charges REAL NOT NULL,
                    net_cash_delta REAL NOT NULL,
                    timestamp_ist TEXT NOT NULL,
                    product TEXT NOT NULL,
                    reasoning TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS paper_audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp_ist TEXT NOT NULL,
                    status TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    price REAL NOT NULL,
                    reason TEXT NOT NULL,
                    order_id TEXT
                );
                """
            )
            row = conn.execute("SELECT cash_inr FROM paper_account WHERE id = 1").fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO paper_account (id, cash_inr) VALUES (1, ?)",
                    (self.cash_inr,),
                )

    def _load_state(self) -> None:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT cash_inr FROM paper_account WHERE id = 1").fetchone()
            if row is not None:
                self.cash_inr = float(row[0])
            for sym, ex, seg, qty, avg_p, rpnl in conn.execute(
                "SELECT symbol, exchange, segment, quantity, avg_price, realized_pnl FROM paper_positions"
            ):
                self.positions[sym] = Position(
                    symbol=sym, exchange=ex, segment=seg, quantity=int(qty),
                    avg_price=float(avg_p), realized_pnl=float(rpnl),
                )
            for rec in conn.execute(
                "SELECT order_id, client_order_id, symbol, exchange, segment, side, quantity, price, "
                "gross_value, charges, net_cash_delta, timestamp_ist, product, reasoning "
                "FROM paper_fills ORDER BY rowid ASC"
            ):
                if rec[1]:
                    self._seen_client_ids.add(rec[1])
                self.fills.append(
                    OrderFill(
                        order_id=rec[0], symbol=rec[2], exchange=rec[3], segment=rec[4],
                        side=rec[5], quantity=int(rec[6]), price=float(rec[7]),
                        gross_value=float(rec[8]), charges=float(rec[9]),
                        net_cash_delta=float(rec[10]), timestamp_ist=rec[11],
                        product=rec[12], reasoning=rec[13],
                    )
                )
            for rec in conn.execute(
                "SELECT timestamp_ist, status, symbol, side, quantity, price, reason, order_id "
                "FROM paper_audit_log ORDER BY id ASC"
            ):
                self.audit_log.append(
                    AuditEntry(
                        timestamp_ist=rec[0], status=rec[1], symbol=rec[2], side=rec[3],
                        quantity=int(rec[4]), price=float(rec[5]), reason=rec[6], order_id=rec[7],
                    )
                )

    def _persist_audit(self, entry: AuditEntry) -> None:
        if self.db_path is None:
            return
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO paper_audit_log (timestamp_ist, status, symbol, side, quantity, price, reason, order_id) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (entry.timestamp_ist, entry.status, entry.symbol, entry.side,
                 entry.quantity, entry.price, entry.reason, entry.order_id),
            )

    def _persist_fill(self, fill: OrderFill, pos: Position, entry: AuditEntry, client_order_id: Optional[str]) -> None:
        if self.db_path is None:
            return
        with closing(self._connect()) as conn, conn:
            conn.execute("UPDATE paper_account SET cash_inr = ? WHERE id = 1", (self.cash_inr,))
            conn.execute(
                "INSERT INTO paper_positions (symbol, exchange, segment, quantity, avg_price, realized_pnl) "
                "VALUES (?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(symbol) DO UPDATE SET quantity=excluded.quantity, avg_price=excluded.avg_price, realized_pnl=excluded.realized_pnl",
                (pos.symbol, pos.exchange, pos.segment, pos.quantity, pos.avg_price, pos.realized_pnl),
            )
            conn.execute(
                "INSERT INTO paper_fills (order_id, client_order_id, symbol, exchange, segment, side, quantity, price, "
                "gross_value, charges, net_cash_delta, timestamp_ist, product, reasoning) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (fill.order_id, client_order_id, fill.symbol, fill.exchange, fill.segment,
                 fill.side, fill.quantity, fill.price, fill.gross_value, fill.charges,
                 fill.net_cash_delta, fill.timestamp_ist, fill.product, fill.reasoning),
            )
            conn.execute(
                "INSERT INTO paper_audit_log (timestamp_ist, status, symbol, side, quantity, price, reason, order_id) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (entry.timestamp_ist, entry.status, entry.symbol, entry.side,
                 entry.quantity, entry.price, entry.reason, entry.order_id),
            )

    def engage_kill_switch(self, reason: str = "Manual halt") -> None:
        """Immediately block all subsequent orders."""
        self.risk.kill_switch_engaged = True
        entry = AuditEntry(
            timestamp_ist=datetime.now(tz=IST).isoformat(),
            status="REJECTED",
            symbol="*",
            side="HALT",
            quantity=0,
            price=0.0,
            reason=f"Kill switch engaged: {reason}",
        )
        self.audit_log.append(entry)
        self._persist_audit(entry)

    def reset_kill_switch(self) -> None:
        """Re-enable paper orders after review."""
        self.risk.kill_switch_engaged = False

    def _reject(self, order: OrderRequest, now_iso: str, reason: str) -> None:
        entry = AuditEntry(
            timestamp_ist=now_iso,
            status="REJECTED",
            symbol=order.symbol,
            side=order.side,
            quantity=order.quantity,
            price=order.price,
            reason=reason,
        )
        self.audit_log.append(entry)
        self._persist_audit(entry)
        raise BrokerSafetyError(reason)

    def place_order(
        self,
        order: OrderRequest,
        *,
        timestamp: Optional[datetime] = None,
    ) -> OrderFill:
        """Validate safety rails, prevent duplicates, deduct charges, and fill."""
        now_dt = datetime.now(tz=IST) if timestamp is None else timestamp
        if now_dt.tzinfo is None:
            now_dt = now_dt.replace(tzinfo=IST)
        else:
            now_dt = now_dt.astimezone(IST)
        now_iso = now_dt.isoformat()

        if order.client_order_id and order.client_order_id in self._seen_client_ids:
            self._reject(
                order,
                now_iso,
                f"Duplicate client_order_id rejected: {order.client_order_id!r}",
            )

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
        pos = self._update_position(order, charges)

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
        entry = AuditEntry(
            timestamp_ist=now_iso,
            status="FILLED",
            symbol=fill.symbol,
            side=fill.side,
            quantity=fill.quantity,
            price=fill.price,
            reason=order.reasoning or "Paper fill",
            order_id=order_id,
        )
        if order.client_order_id:
            self._seen_client_ids.add(order.client_order_id)
        self.fills.append(fill)
        self.audit_log.append(entry)
        self._persist_fill(fill, pos, entry, order.client_order_id)
        return fill

    def _update_position(self, order: OrderRequest, charges: float) -> Position:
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
        return pos
