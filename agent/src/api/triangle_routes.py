"""FastAPI router exposing Triangle's India-only market utilities (NSE, BSE & NFO).

Hardened with:
  - ``require_auth`` dependency on all operational endpoints (matching ``market_routes.py``)
  - Thread-safe per-client sliding-window rate limiter
  - Strict Pydantic input bounds on financial & options-chain payloads
  - Lightweight ``/api/triangle/healthz`` readiness check
"""

from __future__ import annotations

import os
import threading
import time
from collections import defaultdict, deque
from dataclasses import asdict
from datetime import date, datetime
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from backtest.engines.india_fno import (
    DEFAULT_LOT_SIZES,
    calculate_fno_charges,
    estimate_margin,
    monthly_expiry_date,
)
from src.api.security import require_auth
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

# ---------------------------------------------------------------------------
# Sliding-window per-client rate limiter
# ---------------------------------------------------------------------------
_RATE_LOCK = threading.Lock()
_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)
_RATE_WINDOW_SEC = 60.0


def _rate_limit_max() -> int:
    try:
        return max(1, int(os.environ.get("TRIANGLE_RATE_LIMIT_PER_MIN", "60")))
    except ValueError:
        return 60


def enforce_rate_limit(request: Request) -> None:
    """Reject bursts exceeding ``TRIANGLE_RATE_LIMIT_PER_MIN`` per client IP."""
    client_ip = request.client.host if request.client else "unknown"
    limit = _rate_limit_max()
    now = time.monotonic()
    with _RATE_LOCK:
        bucket = _RATE_BUCKETS[client_ip]
        while bucket and (now - bucket[0]) > _RATE_WINDOW_SEC:
            bucket.popleft()
        if len(bucket) >= limit:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded ({limit} requests/min). Retry shortly.",
            )
        bucket.append(now)


def reset_rate_limiter() -> None:
    """Clear in-memory rate-limit buckets (used by tests)."""
    with _RATE_LOCK:
        _RATE_BUCKETS.clear()


# Main authenticated & rate-limited router
router = APIRouter(
    prefix="/api/triangle",
    tags=["triangle-india"],
    dependencies=[Depends(require_auth), Depends(enforce_rate_limit)],
)


class FNOChargeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instrument: Literal["FUT", "OPT"]
    side: Literal["BUY", "SELL"]
    price: float = Field(gt=0, le=1_000_000_000)
    quantity: int = Field(gt=0, le=10_000_000)
    orders: int = Field(default=1, ge=1, le=100)


class MarginEstimateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    instrument: Literal["FUT", "OPT"]
    side: Literal["BUY", "SELL"]
    spot_price: float = Field(gt=0, le=1_000_000_000)
    quantity: int = Field(gt=0, le=10_000_000)
    option_premium: float = Field(default=0.0, ge=0.0, le=1_000_000_000)


class OptionRowPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    strike: float = Field(gt=0, le=1_000_000_000)
    call_oi: int = Field(default=0, ge=0, le=1_000_000_000)
    put_oi: int = Field(default=0, ge=0, le=1_000_000_000)
    call_volume: int = Field(default=0, ge=0, le=1_000_000_000)
    put_volume: int = Field(default=0, ge=0, le=1_000_000_000)
    call_ltp: float = Field(default=0.0, ge=0.0, le=1_000_000_000)
    put_ltp: float = Field(default=0.0, ge=0.0, le=1_000_000_000)


class OptionsAnalyticsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    underlying: str = Field(min_length=1, max_length=32)
    spot_price: float = Field(gt=0, le=1_000_000_000)
    rows: list[OptionRowPayload] = Field(min_length=1, max_length=500)
    expiry: Optional[date] = None


@router.get("/healthz")
def get_healthz() -> dict[str, object]:
    """Readiness probe reporting IST timestamp and core Triangle India status."""
    now_ist = datetime.now(tz=IST)
    return {
        "status": "ok",
        "service": "triangle-india-api",
        "timezone": DEFAULT_TIMEZONE,
        "timestamp_ist": now_ist.isoformat(),
        "is_market_open": is_market_open_ist(now_ist),
        "brokers_registered": len(list_supported_brokers()),
    }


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
    symbol: str = Query(..., min_length=1, max_length=32),
    exchange: str = Query(DEFAULT_EXCHANGE, max_length=8),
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
