"""India NFO (Futures & Options) contract, cost, expiry, and margin model.

Models NSE derivatives (NIFTY, BANKNIFTY, FINNIFTY, MIDCPNIFTY, NIFTYNXT50,
and stock F&O) using configurable, broker-verifiable defaults.

NOTE: SEBI and NSE periodically revise lot sizes, expiry days, and statutory
charges (STT, exchange transaction charges, stamp duty). Always verify rates
against the latest NSE circular / broker schedule before live trading.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from typing import Iterable, Literal, Optional

from src.india_calendar import adjust_expiry_for_holiday

InstrumentType = Literal["FUT", "OPT"]
OrderSide = Literal["BUY", "SELL"]

# Configurable default index lot sizes (verify periodically against NSE circular).
DEFAULT_LOT_SIZES: dict[str, int] = {
    "NIFTY": 75,
    "BANKNIFTY": 30,
    "FINNIFTY": 65,
    "MIDCPNIFTY": 120,
    "NIFTYNXT50": 25,
}

# Default monthly expiry weekday per index (0=Mon, 1=Tue, 2=Wed, 3=Thu, 4=Fri).
# Configurable so changes in NSE expiry schedules require no code edits.
DEFAULT_EXPIRY_WEEKDAY: int = 3  # Thursday


@dataclass(frozen=True)
class FNOCostSchedule:
    """Statutory and brokerage rates for Indian F&O trades."""

    brokerage_per_order: float = 20.0      # Flat ₹20/executed order (discount broker default)
    stt_futures_sell: float = 0.0002       # 0.02% on sell turnover (futures)
    stt_options_sell: float = 0.001        # 0.10% on sell premium (options)
    exchange_txn_futures: float = 0.0000173  # NSE futures txn charge (~0.00173%)
    exchange_txn_options: float = 0.0003503  # NSE options txn charge (~0.03503% of premium)
    sebi_fee: float = 0.000001             # ₹10 / crore (0.0001%)
    stamp_duty_futures_buy: float = 0.00002  # 0.002% on buy turnover (futures)
    stamp_duty_options_buy: float = 0.00003  # 0.003% on buy premium (options)
    gst_rate: float = 0.18                 # 18% GST on (brokerage + exchange txn + SEBI fee)


@dataclass(frozen=True)
class FNOCostBreakdown:
    """Itemized INR cost breakdown for a single executed F&O order."""

    turnover: float
    brokerage: float
    stt: float
    exchange_txn: float
    sebi_fee: float
    stamp_duty: float
    gst: float

    @property
    def total(self) -> float:
        return (
            self.brokerage
            + self.stt
            + self.exchange_txn
            + self.sebi_fee
            + self.stamp_duty
            + self.gst
        )


from src.india_fno_universe import ALL_FNO_LOT_SIZES


def get_lot_size(
    underlying: str,
    overrides: Optional[dict[str, int]] = None,
) -> int:
    """Return the contract lot size for an NFO index or stock underlying."""
    key = underlying.strip().upper().removesuffix(".NS").removesuffix(".BO")
    table = {**ALL_FNO_LOT_SIZES, **DEFAULT_LOT_SIZES, **(overrides or {})}
    if key not in table:
        raise KeyError(
            f"Unknown NFO lot size for {underlying!r}; pass it via overrides."
        )
    lot = int(table[key])
    if lot <= 0:
        raise ValueError(f"Lot size must be positive for {underlying!r}, got {lot}")
    return lot


def round_lots(raw_qty: float, lot_size: int) -> int:
    """Round a raw share/unit quantity down to the nearest whole F&O lot."""
    if lot_size <= 0:
        raise ValueError(f"lot_size must be positive, got {lot_size}")
    if raw_qty <= 0:
        return 0
    return int(raw_qty // lot_size) * lot_size


def monthly_expiry_date(
    year: int,
    month: int,
    *,
    weekday: int = DEFAULT_EXPIRY_WEEKDAY,
    holidays: Optional[Iterable[date]] = None,
) -> date:
    """Return the holiday-adjusted monthly F&O expiry date for ``(year, month)``."""
    if not (1 <= month <= 12):
        raise ValueError(f"month must be 1..12, got {month}")
    if not (0 <= weekday <= 4):
        raise ValueError(f"weekday must be 0..4 (Mon..Fri), got {weekday}")

    last_day = calendar.monthrange(year, month)[1]
    cursor = date(year, month, last_day)
    while cursor.weekday() != weekday:
        cursor = date(year, month, cursor.day - 1)
    return adjust_expiry_for_holiday(cursor, holidays=holidays)


def calculate_fno_charges(
    *,
    instrument: InstrumentType,
    side: OrderSide,
    price: float,
    quantity: int,
    orders: int = 1,
    schedule: Optional[FNOCostSchedule] = None,
) -> FNOCostBreakdown:
    """Compute itemized Indian statutory and brokerage charges for an F&O order."""
    if price < 0 or quantity < 0 or orders < 0:
        raise ValueError("price, quantity, and orders must be non-negative")

    cfg = schedule or FNOCostSchedule()
    turnover = float(price) * int(quantity)
    brokerage = cfg.brokerage_per_order * orders if turnover > 0 else 0.0

    is_fut = instrument == "FUT"
    if not is_fut and instrument != "OPT":
        raise ValueError(f"Unsupported instrument {instrument!r}; expected 'FUT' or 'OPT'")
    if side not in ("BUY", "SELL"):
        raise ValueError(f"Unsupported side {side!r}; expected 'BUY' or 'SELL'")

    stt_rate = (cfg.stt_futures_sell if is_fut else cfg.stt_options_sell) if side == "SELL" else 0.0
    txn_rate = cfg.exchange_txn_futures if is_fut else cfg.exchange_txn_options
    stamp_rate = (cfg.stamp_duty_futures_buy if is_fut else cfg.stamp_duty_options_buy) if side == "BUY" else 0.0

    stt = turnover * stt_rate
    exchange_txn = turnover * txn_rate
    sebi_fee = turnover * cfg.sebi_fee
    stamp_duty = turnover * stamp_rate
    gst = (brokerage + exchange_txn + sebi_fee) * cfg.gst_rate

    return FNOCostBreakdown(
        turnover=round(turnover, 2),
        brokerage=round(brokerage, 2),
        stt=round(stt, 2),
        exchange_txn=round(exchange_txn, 2),
        sebi_fee=round(sebi_fee, 4),
        stamp_duty=round(stamp_duty, 2),
        gst=round(gst, 2),
    )


def estimate_margin(
    *,
    instrument: InstrumentType,
    side: OrderSide,
    spot_price: float,
    quantity: int,
    option_premium: float = 0.0,
    span_pct: float = 0.12,
    exposure_pct: float = 0.03,
) -> float:
    """Approximate INR margin required for an NFO position (SPAN + Exposure).

    - Long options require only the option premium upfront.
    - Futures and short options require ``(span_pct + exposure_pct)`` of notional.
    """
    if spot_price < 0 or quantity < 0 or option_premium < 0:
        raise ValueError("spot_price, quantity, and option_premium must be non-negative")
    if instrument == "OPT" and side == "BUY":
        return round(option_premium * quantity, 2)
    notional = spot_price * quantity
    return round(notional * (span_pct + exposure_pct), 2)
