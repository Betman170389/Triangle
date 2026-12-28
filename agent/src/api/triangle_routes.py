"""FastAPI router exposing Triangle's India-only market utilities (NSE, BSE & NFO)."""

from __future__ import annotations

from dataclasses import asdict
from datetime import date, datetime
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backtest.engines.india_fno import (
    DEFAULT_LOT_SIZES,
    calculate_fno_charges,
    estimate_margin,
    monthly_expiry_date,
)
from src.brokers.india_broker import list_supported_brokers
from src.india_calendar import IST, is_market_open_ist, is_trading_day, next_trading_day
from src.india_config import (
    DEFAULT_BENCHMARK,
    DEFAULT_CURRENCY,
    DEFAULT_CURRENCY_SYMBOL,
    DEFAULT_EXCHANGE,
    DEFAULT_LOCALE,
    DEFAULT_MARKET,
    DEFAULT_TIMEZONE,
    INDEX_BENCHMARKS,
    MARKET_CLOSE_IST,
    MARKET_OPEN_IST,
    NIFTY_CORE_UNIVERSE,
    PRE_OPEN_END_IST,
    PRE_OPEN_START_IST,
    SUPPORTED_EXCHANGES,
    format_inr,
    normalize_indian_symbol,
)
from src.india_options_analytics import OptionStrikeRow, analyze_options_chain
from src.triangle_prompts import INDIAN_STARTER_PROMPTS

router = APIRouter(prefix="/api/triangle", tags=["triangle-india"])


class FNOChargeRequest(BaseModel):
    instrument: Literal["FUT", "OPT"]
    side: Literal["BUY", "SELL"]
    price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    orders: int = Field(default=1, ge=1)


class MarginEstimateRequest(BaseModel):
    instrument: Literal["FUT", "OPT"]
    side: Literal["BUY", "SELL"]
    spot_price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    option_premium: float = Field(default=0.0, ge=0.0)


class OptionRowPayload(BaseModel):
    strike: float
    call_oi: int = 0
    put_oi: int = 0
    call_volume: int = 0
    put_volume: int = 0
    call_ltp: float = 0.0
    put_ltp: float = 0.0


class OptionsAnalyticsRequest(BaseModel):
    underlying: str
    spot_price: float = Field(gt=0)
    rows: list[OptionRowPayload]
    expiry: Optional[date] = None


@router.get("/defaults")
def get_triangle_defaults() -> dict[str, object]:
    """Return Triangle's India-only market, currency, session, and starter defaults."""
    return {
        "market": DEFAULT_MARKET,
        "exchange": DEFAULT_EXCHANGE,
        "supported_exchanges": list(SUPPORTED_EXCHANGES),
        "benchmark": DEFAULT_BENCHMARK,
        "index_benchmarks": INDEX_BENCHMARKS,
        "currency": DEFAULT_CURRENCY,
        "currency_symbol": DEFAULT_CURRENCY_SYMBOL,
        "locale": DEFAULT_LOCALE,
        "timezone": DEFAULT_TIMEZONE,
        "session_ist": {
            "pre_open_start": PRE_OPEN_START_IST,
            "pre_open_end": PRE_OPEN_END_IST,
            "open": MARKET_OPEN_IST,
            "close": MARKET_CLOSE_IST,
        },
        "lot_sizes": DEFAULT_LOT_SIZES,
        "core_universe": list(NIFTY_CORE_UNIVERSE),
        "starter_prompts": list(INDIAN_STARTER_PROMPTS),
    }


@router.get("/symbol")
def resolve_symbol(
    symbol: str = Query(..., min_length=1),
    exchange: str = Query(DEFAULT_EXCHANGE),
) -> dict[str, str]:
    """Normalize a bare NSE/BSE ticker or index alias to Yahoo/Triangle format."""
    try:
        normalized = normalize_indian_symbol(symbol, exchange=exchange)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"input": symbol, "exchange": exchange.upper(), "normalized": normalized}


@router.get("/market-status")
def get_market_status() -> dict[str, object]:
    """Report whether NSE/BSE cash and F&O markets are currently open (IST)."""
    now_ist = datetime.now(tz=IST)
    today = now_ist.date()
    return {
        "timestamp_ist": now_ist.isoformat(),
        "is_trading_day": is_trading_day(today),
        "is_market_open": is_market_open_ist(now_ist),
        "is_pre_open": is_market_open_ist(now_ist, include_pre_open=True)
        and not is_market_open_ist(now_ist),
        "next_trading_day": next_trading_day(today).isoformat(),
    }


@router.get("/expiry")
def get_monthly_expiry(
    year: int = Query(..., ge=2020, le=2050),
    month: int = Query(..., ge=1, le=12),
) -> dict[str, object]:
    """Return the holiday-adjusted monthly F&O expiry date for ``(year, month)``."""
    expiry = monthly_expiry_date(year, month)
    return {"year": year, "month": month, "expiry": expiry.isoformat()}


@router.post("/fno-charges")
def post_fno_charges(payload: FNOChargeRequest) -> dict[str, object]:
    """Calculate itemized statutory and brokerage charges for an NFO order."""
    breakdown = calculate_fno_charges(
        instrument=payload.instrument,
        side=payload.side,
        price=payload.price,
        quantity=payload.quantity,
        orders=payload.orders,
    )
    data = asdict(breakdown)
    data["total"] = round(breakdown.total, 2)
    data["total_formatted"] = format_inr(breakdown.total)
    return data


@router.post("/margin")
def post_margin_estimate(payload: MarginEstimateRequest) -> dict[str, object]:
    """Estimate approximate SPAN + Exposure margin in INR for an NFO position."""
    margin = estimate_margin(
        instrument=payload.instrument,
        side=payload.side,
        spot_price=payload.spot_price,
        quantity=payload.quantity,
        option_premium=payload.option_premium,
    )
    return {"estimated_margin_inr": margin, "formatted": format_inr(margin)}


@router.post("/options-analytics")
def post_options_analytics(payload: OptionsAnalyticsRequest) -> dict[str, object]:
    """Analyze an NSE/NFO options chain snapshot (PCR, Max Pain, straddle, S/R)."""
    if not payload.rows:
        raise HTTPException(status_code=400, detail="rows cannot be empty")
    rows = [OptionStrikeRow(**row.model_dump()) for row in payload.rows]
    summary = analyze_options_chain(
        underlying=payload.underlying,
        spot_price=payload.spot_price,
        rows=rows,
        expiry=payload.expiry,
    )
    return asdict(summary)


@router.get("/brokers")
def get_brokers() -> dict[str, object]:
    """List supported Indian brokers and their local-only env variable requirements."""
    return {"brokers": list_supported_brokers()}


@router.get("/registry")
def get_india_registry() -> dict[str, object]:
    """Return India-filtered Desk roles, team templates, and skills."""
    from src.india_registry import get_india_registry_summary
    return get_india_registry_summary()


@router.get("/fno-universe")
def get_fno_universe(
    include_indices: bool = Query(True),
    include_stocks: bool = Query(True),
) -> dict[str, object]:
    """Return NSE F&O index and stock lot-size universe."""
    from src.india_fno_universe import list_fno_symbols
    symbols = list_fno_symbols(
        include_indices=include_indices,
        include_stocks=include_stocks,
    )
    return {"count": len(symbols), "symbols": symbols}


@router.get("/option-chain-feeds")
def get_option_chain_feeds() -> dict[str, object]:
    """List supported live NFO option-chain feed adapters."""
    from src.brokers.option_chain_feed import supported_option_chain_feeds
    return {"feeds": supported_option_chain_feeds()}
