# Triangle — Indian Market Use Cases & Code Examples

Practical examples demonstrating Triangle's India-only core modules (`NSE`, `BSE`, and `NFO`).

---

## 1. Normalize Indian Equity & Index Symbols

```python
from src.india_config import format_inr, normalize_indian_symbol

print(normalize_indian_symbol("RELIANCE"))            # RELIANCE.NS
print(normalize_indian_symbol("tcs", exchange="BSE")) # TCS.BO
print(normalize_indian_symbol("NIFTY 50"))            # ^NSEI
print(normalize_indian_symbol("BANKNIFTY"))           # ^NSEBANK
print(format_inr(1234567.5))                          # ₹12,34,567.50
```

## 2. Check IST Market Hours & Holiday-Adjusted Expiry

```python
from datetime import date
from src.india_calendar import is_market_open_ist, is_trading_day
from backtest.engines.india_fno import monthly_expiry_date

print("Market open right now (IST)?", is_market_open_ist())
print("Christmas 2026 trading day?", is_trading_day(date(2026, 12, 25)))
print("Dec 2026 monthly expiry:", monthly_expiry_date(2026, 12))  # 2026-12-31
```

## 3. Compute Itemized NFO F&O Charges & Margin

```python
from backtest.engines.india_fno import (
    calculate_fno_charges,
    estimate_margin,
    get_lot_size,
)

qty = get_lot_size("NIFTY")  # 75
charges = calculate_fno_charges(
    instrument="OPT",
    side="SELL",
    price=120.0,
    quantity=qty,
)
margin = estimate_margin(
    instrument="OPT",
    side="SELL",
    spot_price=25000.0,
    quantity=qty,
    option_premium=120.0,
)
print(f"Total Charges: ₹{charges.total:.2f}")
print(f"Estimated Margin: ₹{margin:,.0f}")
```

## 4. Analyze an NSE Options Chain (PCR, Max Pain, Straddle)

```python
from datetime import date
from src.india_options_analytics import OptionStrikeRow, analyze_options_chain

rows = [
    OptionStrikeRow(strike=24900, call_oi=200_000, put_oi=450_000, call_ltp=190, put_ltp=75),
    OptionStrikeRow(strike=25000, call_oi=600_000, put_oi=650_000, call_ltp=130, put_ltp=120),
    OptionStrikeRow(strike=25100, call_oi=700_000, put_oi=200_000, call_ltp=80, put_ltp=175),
]
summary = analyze_options_chain(
    underlying="NIFTY",
    spot_price=25010.0,
    rows=rows,
    expiry=date(2026, 12, 31),
)
print(summary)
```

## 5. Run a Safe Paper Trade with Statutory Charges & Audit Log

```python
from datetime import datetime
from src.brokers import OrderRequest, PaperIndiaBroker
from src.india_calendar import IST

broker = PaperIndiaBroker(initial_cash_inr=500_000.0)
fill = broker.place_order(
    OrderRequest(
        symbol="RELIANCE.NS",
        exchange="NSE",
        segment="EQ",
        side="BUY",
        quantity=10,
        price=2500.0,
        product="CNC",
        reasoning="20/50 EMA breakout on NSE daily close",
    ),
    timestamp=datetime(2026, 12, 28, 10, 30, tzinfo=IST),
)
print(fill.order_id, f"Charges: ₹{fill.charges:.2f}")
```
