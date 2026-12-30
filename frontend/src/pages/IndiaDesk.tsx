import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { ArrowRight, Calculator, Calendar, Check, Clock, Copy, ExternalLink, ShieldCheck, Triangle, Wifi, WifiOff } from "lucide-react";
import { toast } from "sonner";
import { INDIA_DEFAULTS, NIFTY_CORE_SYMBOLS, formatINR, validateIndianSymbol } from "@/lib/india";
import {
  triangleApi,
  type TriangleBrokerSpec,
  type TriangleMarketStatus,
} from "@/lib/triangleApi";
import { OptionChainPanel } from "@/components/india/OptionChainPanel";
import { PaperTradingPanel } from "@/components/india/PaperTradingPanel";

interface FNOEstimate {
  turnover: number;
  brokerage: number;
  stt: number;
  exchange_txn: number;
  sebi_fee: number;
  stamp_duty: number;
  gst: number;
  total: number;
  margin: number;
}

const LOT_SIZES: Record<string, number> = {
  NIFTY: 75,
  BANKNIFTY: 30,
  FINNIFTY: 65,
  MIDCPNIFTY: 120,
  NIFTYNXT50: 25,
};

const FALLBACK_BROKERS: TriangleBrokerSpec[] = [
  {
    id: "paper",
    name: "Triangle Paper Broker (Simulated)",
    segments: ["NSE", "BSE", "NFO"],
    env_vars: [],
    docs_url: "",
    live_supported: false,
  },
  {
    id: "zerodha",
    name: "Zerodha Kite Connect",
    segments: ["NSE", "BSE", "NFO"],
    env_vars: ["KITE_API_KEY", "KITE_API_SECRET", "KITE_ACCESS_TOKEN"],
    docs_url: "https://kite.trade/docs/connect/v3/",
    live_supported: true,
  },
  {
    id: "dhan",
    name: "Dhan HQ",
    segments: ["NSE", "BSE", "NFO"],
    env_vars: ["DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN"],
    docs_url: "https://dhanhq.co/docs/v2/",
    live_supported: true,
  },
  {
    id: "fyers",
    name: "Fyers API v3",
    segments: ["NSE", "BSE", "NFO"],
    env_vars: ["FYERS_APP_ID", "FYERS_SECRET_KEY", "FYERS_ACCESS_TOKEN"],
    docs_url: "https://myapi.fyers.in/docsv3",
    live_supported: true,
  },
  {
    id: "angelone",
    name: "Angel One SmartAPI",
    segments: ["NSE", "BSE", "NFO"],
    env_vars: ["ANGEL_API_KEY", "ANGEL_CLIENT_ID", "ANGEL_TOTP_SECRET"],
    docs_url: "https://smartapi.angelbroking.com/docs",
    live_supported: true,
  },
];

const STARTER_PROMPTS = [
  {
    title: "NIFTY 50 Momentum Backtest",
    prompt: "Backtest a 20/50 EMA crossover on RELIANCE.NS, TCS.NS, and HDFCBANK.NS over 2 years with INR statutory charges vs ^NSEI.",
  },
  {
    title: "BANKNIFTY Expiry Structure",
    prompt: "Analyze the BANKNIFTY options chain: PCR, Max Pain, ATM straddle implied move, and Call/Put OI support & resistance.",
  },
  {
    title: "F&O Cost & Margin Check",
    prompt: "Compute statutory charges and estimated SPAN+Exposure margin for 2 lots of NIFTY Futures.",
  },
  {
    title: "NSE Sector Rotation Scan",
    prompt: "Compare 90-day relative strength across TCS.NS, HDFCBANK.NS, SUNPHARMA.NS, and M&M.NS.",
  },
];

function computeLocalFNOEstimate(params: {
  instrument: "FUT" | "OPT";
  side: "BUY" | "SELL";
  price: number;
  spotPrice: number;
  quantity: number;
}): FNOEstimate | null {
  const { instrument, side, price, spotPrice, quantity } = params;
  if (
    !Number.isFinite(price) ||
    !Number.isFinite(spotPrice) ||
    !Number.isFinite(quantity) ||
    price <= 0 ||
    spotPrice <= 0 ||
    quantity <= 0
  ) {
    return null;
  }
  const turnover = price * quantity;
  const brokerage = turnover > 0 ? 20 : 0;
  const isFut = instrument === "FUT";
  const sttRate = side === "SELL" ? (isFut ? 0.0002 : 0.001) : 0;
  const txnRate = isFut ? 0.0000173 : 0.0003503;
  const stampRate = side === "BUY" ? (isFut ? 0.00002 : 0.00003) : 0;

  const stt = turnover * sttRate;
  const exchange_txn = turnover * txnRate;
  const sebi_fee = turnover * 0.000001;
  const stamp_duty = turnover * stampRate;
  const gst = (brokerage + exchange_txn + sebi_fee) * 0.18;
  const total = brokerage + stt + exchange_txn + sebi_fee + stamp_duty + gst;
  const margin = !isFut && side === "BUY" ? price * quantity : spotPrice * quantity * 0.15;

  return { turnover, brokerage, stt, exchange_txn, sebi_fee, stamp_duty, gst, total, margin };
}

export function IndiaDesk() {
  const navigate = useNavigate();
  const [istClock, setIstClock] = useState("");
  const [apiConnected, setApiConnected] = useState(false);
  const [marketStatus, setMarketStatus] = useState<TriangleMarketStatus | null>(null);
  const [monthlyExpiry, setMonthlyExpiry] = useState<string | null>(null);
  const [brokers, setBrokers] = useState<TriangleBrokerSpec[]>(FALLBACK_BROKERS);
  const [copiedPrompt, setCopiedPrompt] = useState<string | null>(null);

  const [symbolInput, setSymbolInput] = useState("RELIANCE");
  const [exchange, setExchange] = useState<"NSE" | "BSE">("NSE");

  const [underlying, setUnderlying] = useState("NIFTY");
  const [instrument, setInstrument] = useState<"FUT" | "OPT">("OPT");
  const [side, setSide] = useState<"BUY" | "SELL">("SELL");
  const [lots, setLots] = useState(1);
  const [price, setPrice] = useState(120);
  const [spotPrice, setSpotPrice] = useState(25000);
  const [liveEstimate, setLiveEstimate] = useState<FNOEstimate | null>(null);

  useEffect(() => {
    const updateClock = () => {
      try {
        setIstClock(
          new Intl.DateTimeFormat("en-IN", {
            timeZone: INDIA_DEFAULTS.timezone,
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hour12: false,
          }).format(new Date()),
        );
      } catch {
        setIstClock("IST");
      }
    };
    updateClock();
    const timer = window.setInterval(updateClock, 1000);
    return () => window.clearInterval(timer);
  }, []);

  // Load live market status, current monthly expiry, and broker specs from FastAPI
  useEffect(() => {
    const controller = new AbortController();
    const now = new Date();
    Promise.all([
      triangleApi.getMarketStatus(controller.signal),
      triangleApi.getMonthlyExpiry(now.getFullYear(), now.getMonth() + 1, controller.signal),
      triangleApi.getBrokers(controller.signal),
    ])
      .then(([status, exp, brokerRes]) => {
        setMarketStatus(status);
        setMonthlyExpiry(exp.expiry);
        if (brokerRes.brokers.length > 0) setBrokers(brokerRes.brokers);
        setApiConnected(true);
      })
      .catch(() => {
        setApiConnected(false);
      });
    return () => controller.abort();
  }, []);

  const symbolCheck = useMemo(
    () => validateIndianSymbol(symbolInput, exchange),
    [symbolInput, exchange],
  );

  const lotSize = LOT_SIZES[underlying] ?? 75;
  const quantity = Math.max(lots, 0) * lotSize;

  const calcError = useMemo(() => {
    if (!Number.isFinite(lots) || lots < 1 || !Number.isInteger(lots)) {
      return "Lots must be a whole number of at least 1.";
    }
    if (!Number.isFinite(price) || price <= 0) {
      return "Order price must be greater than ₹0.";
    }
    if (!Number.isFinite(spotPrice) || spotPrice <= 0) {
      return "Spot price must be greater than ₹0.";
    }
    return null;
  }, [lots, price, spotPrice]);

  const localEstimate = useMemo(
    () => (calcError ? null : computeLocalFNOEstimate({ instrument, side, price, spotPrice, quantity })),
    [calcError, instrument, side, price, spotPrice, quantity],
  );

  // Use backend F&O charge & margin calculation when API is reachable and inputs are valid
  useEffect(() => {
    if (!apiConnected || calcError || quantity <= 0 || price <= 0 || spotPrice <= 0) {
      setLiveEstimate(null);
      return;
    }
    const controller = new AbortController();
    Promise.all([
      triangleApi.calculateFNOCharges({ instrument, side, price, quantity }, controller.signal),
      triangleApi.estimateMargin(
        { instrument, side, spot_price: spotPrice, quantity, option_premium: price },
        controller.signal,
      ),
    ])
      .then(([charges, marginRes]) => {
        setLiveEstimate({
          turnover: charges.turnover,
          brokerage: charges.brokerage,
          stt: charges.stt,
          exchange_txn: charges.exchange_txn,
          sebi_fee: charges.sebi_fee,
          stamp_duty: charges.stamp_duty,
          gst: charges.gst,
          total: charges.total,
          margin: marginRes.estimated_margin_inr,
        });
      })
      .catch(() => {
        setLiveEstimate(null);
      });
    return () => controller.abort();
  }, [apiConnected, calcError, instrument, side, price, spotPrice, quantity]);

  const estimate = calcError ? null : (liveEstimate ?? localEstimate);

  const handleCopyPrompt = async (title: string, prompt: string) => {
    try {
      await navigator.clipboard.writeText(prompt);
      setCopiedPrompt(title);
      toast.success(`Copied workflow prompt: ${title}`);
      window.setTimeout(() => {
        setCopiedPrompt((prev) => (prev === title ? null : prev));
      }, 1800);
    } catch {
      toast.error("Could not copy automatically. Select and copy the prompt text.");
    }
  };

  return (
    <div className="mx-auto max-w-7xl space-y-4 p-4 sm:p-5">
      {/* Compact Terminal Header */}
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-border/70 pb-3">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[#FF5A1F]/15 text-[#FF5A1F] ring-1 ring-[#FF5A1F]/35">
            <Triangle className="h-4 w-4" />
          </div>
          <div>
            <h1 className="text-lg font-semibold leading-tight tracking-tight text-foreground">
              Triangle India Desk
            </h1>
            <p className="text-xs text-muted-foreground">
              NSE, BSE &amp; NFO · Benchmark <span className="tri-num text-foreground/90">{INDIA_DEFAULTS.benchmark}</span> · Research &amp; Paper Terminal
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-1.5 rounded-md border border-border/80 bg-card px-2.5 py-1.5 text-xs">
            {apiConnected ? (
              <>
                <Wifi className="h-3.5 w-3.5 text-emerald-500" />
                <span className="font-medium text-emerald-500">Live API</span>
              </>
            ) : (
              <>
                <WifiOff className="h-3.5 w-3.5 text-amber-500" />
                <span className="text-muted-foreground">Local Fallback</span>
              </>
            )}
          </div>
          <div className="flex items-center gap-1.5 rounded-md border border-border/80 bg-card px-2.5 py-1.5 text-xs">
            <Clock className="h-3.5 w-3.5 text-[#FF5A1F]" />
            <span className="tri-num font-medium text-foreground">{istClock} IST</span>
            <span className="text-muted-foreground">
              · {marketStatus
                ? marketStatus.is_market_open
                  ? "Market Open"
                  : marketStatus.is_pre_open
                    ? "Pre-Open"
                    : "Market Closed"
                : `${INDIA_DEFAULTS.marketOpenIST}–${INDIA_DEFAULTS.marketCloseIST}`}
            </span>
          </div>
        </div>
      </header>

      {/* High-Density KPI Ribbon (1 Featured Electric Orange Tile) */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <div className="tri-hero-tile rounded-xl p-3.5">
          <div className="text-[11px] font-medium uppercase tracking-wider text-white/80">Execution Mode</div>
          <div className="mt-1 flex items-baseline justify-between gap-2">
            <span className="text-base font-semibold tracking-tight">PAPER MODE</span>
            <span className="tri-num rounded bg-black/25 px-1.5 py-0.5 text-[10px] font-medium">Simulated</span>
          </div>
          <div className="mt-1 text-[11px] text-white/80">Safety cap enforced: ₹5,00,000</div>
        </div>
        <div className="tri-panel p-3.5">
          <div className="text-[11px] font-medium uppercase tracking-wider text-muted-foreground">Exchange Session</div>
          <div className="mt-1 text-base font-semibold text-foreground">
            {marketStatus
              ? marketStatus.is_market_open
                ? "Market Open"
                : marketStatus.is_pre_open
                  ? "Pre-Open"
                  : "Market Closed"
              : `${INDIA_DEFAULTS.marketOpenIST}–${INDIA_DEFAULTS.marketCloseIST}`}
          </div>
          <div className="tri-num mt-1 text-[11px] text-muted-foreground">
            {marketStatus ? `Next: ${marketStatus.next_trading_day}` : "IST · Mon–Fri"}
          </div>
        </div>
        <div className="tri-panel p-3.5">
          <div className="flex items-center justify-between text-[11px] font-medium uppercase tracking-wider text-muted-foreground">
            <span>Monthly Expiry</span>
            <Calendar className="h-3.5 w-3.5 text-[#FF5A1F]" />
          </div>
          <div className="tri-num mt-1 text-base font-semibold text-foreground">
            {monthlyExpiry ?? "—"}
          </div>
          <div className="mt-1 text-[11px] text-muted-foreground">NFO Index &amp; Stock F&amp;O</div>
        </div>
        <div className="tri-panel p-3.5">
          <div className="text-[11px] font-medium uppercase tracking-wider text-muted-foreground">Broker Adapters</div>
          <div className="tri-num mt-1 text-base font-semibold text-foreground">
            {brokers.length} Configured
          </div>
          <div className="mt-1 text-[11px] text-muted-foreground">Paper default · Zero live orders</div>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        {/* Symbol Normalizer */}
        <section className="tri-panel space-y-3 p-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold tracking-tight text-foreground">NSE / BSE Symbol Resolver</h2>
            <span className="rounded bg-[#FF5A1F]/12 px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider text-[#FF5A1F]">Canonical</span>
          </div>
          <div className="flex flex-wrap gap-2">
            <input
              type="text"
              value={symbolInput}
              onChange={(e) => setSymbolInput(e.target.value)}
              placeholder="RELIANCE, TCS, BANKNIFTY..."
              className="min-w-0 flex-1 rounded-md border border-border bg-background px-3 py-1.5 text-sm outline-none focus:ring-2 focus:ring-[#FF5A1F]/50"
            />
            <select
              value={exchange}
              onChange={(e) => setExchange(e.target.value as "NSE" | "BSE")}
              className="rounded-md border border-border bg-background px-2.5 py-1.5 text-xs font-medium"
            >
              <option value="NSE">NSE (.NS)</option>
              <option value="BSE">BSE (.BO)</option>
            </select>
          </div>
          <div className="flex items-center gap-2 rounded-lg border border-border/60 bg-background/70 px-3 py-2 text-xs">
            <span className="text-muted-foreground">Resolved:</span>
            <ArrowRight className="h-3.5 w-3.5 text-[#FF5A1F]" />
            <code className="tri-num text-sm font-semibold text-foreground">
              {symbolCheck.valid ? symbolCheck.normalized : "—"}
            </code>
          </div>
          {!symbolCheck.valid && symbolCheck.error && (
            <p role="alert" className="text-xs font-medium text-amber-500">
              {symbolCheck.error}
            </p>
          )}
          <div className="flex flex-wrap gap-1.5">
            {NIFTY_CORE_SYMBOLS.map((sym) => (
              <button
                key={sym}
                type="button"
                onClick={() => setSymbolInput(sym.replace(".NS", ""))}
                className="tri-num rounded border border-border/70 bg-background px-2 py-0.5 text-[11px] text-muted-foreground transition-colors hover:border-[#FF5A1F]/50 hover:text-foreground"
              >
                {sym.replace(".NS", "")}
              </button>
            ))}
          </div>
        </section>

        {/* F&O Charges & Margin Calculator */}
        <section className="tri-panel space-y-3 p-4">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Calculator className="h-4 w-4 text-[#FF5A1F]" />
              <h2 className="text-sm font-semibold tracking-tight text-foreground">NFO F&amp;O Charges &amp; Margin</h2>
            </div>
            <span className="tri-num rounded border border-border/70 bg-background px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider text-muted-foreground">
              {calcError ? "invalid input" : liveEstimate ? "via FastAPI" : "local estimate"}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
            <label className="space-y-1 text-[11px] text-muted-foreground">
              <span>Underlying</span>
              <select
                value={underlying}
                onChange={(e) => setUnderlying(e.target.value)}
                className="w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
              >
                {Object.keys(LOT_SIZES).map((k) => (
                  <option key={k} value={k}>
                    {k} (lot {LOT_SIZES[k]})
                  </option>
                ))}
              </select>
            </label>
            <label className="space-y-1 text-[11px] text-muted-foreground">
              <span>Segment</span>
              <select
                value={instrument}
                onChange={(e) => setInstrument(e.target.value as "FUT" | "OPT")}
                className="w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
              >
                <option value="OPT">Options (OPT)</option>
                <option value="FUT">Futures (FUT)</option>
              </select>
            </label>
            <label className="space-y-1 text-[11px] text-muted-foreground">
              <span>Side</span>
              <select
                value={side}
                onChange={(e) => setSide(e.target.value as "BUY" | "SELL")}
                className="w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
              >
                <option value="SELL">SELL</option>
                <option value="BUY">BUY</option>
              </select>
            </label>
            <label className="space-y-1 text-[11px] text-muted-foreground">
              <span>Lots ({quantity} qty)</span>
              <input
                type="number"
                min={1}
                step={1}
                value={lots}
                onChange={(e) => setLots(e.target.value === "" ? 0 : Number(e.target.value))}
                className="tri-num w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
              />
            </label>
            <label className="space-y-1 text-[11px] text-muted-foreground">
              <span>Order Price (₹)</span>
              <input
                type="number"
                min={0.05}
                step={0.5}
                value={price}
                onChange={(e) => setPrice(e.target.value === "" ? 0 : Number(e.target.value))}
                className="tri-num w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
              />
            </label>
            <label className="space-y-1 text-[11px] text-muted-foreground">
              <span>Spot Price (₹)</span>
              <input
                type="number"
                min={1}
                step={50}
                value={spotPrice}
                onChange={(e) => setSpotPrice(e.target.value === "" ? 0 : Number(e.target.value))}
                className="tri-num w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
              />
            </label>
          </div>

          {calcError && (
            <p
              role="alert"
              className="rounded-md border border-amber-500/40 bg-amber-500/10 px-2.5 py-1.5 text-xs font-medium text-amber-500"
            >
              {calcError}
            </p>
          )}

          <div className="grid grid-cols-2 gap-2 rounded-lg border border-border/60 bg-background/70 p-2.5 text-xs sm:grid-cols-4">
            <div><span className="text-[11px] text-muted-foreground">Brokerage</span><div className="tri-num font-medium">{estimate ? formatINR(estimate.brokerage) : "—"}</div></div>
            <div><span className="text-[11px] text-muted-foreground">STT</span><div className="tri-num font-medium">{estimate ? formatINR(estimate.stt) : "—"}</div></div>
            <div><span className="text-[11px] text-muted-foreground">NSE Txn</span><div className="tri-num font-medium">{estimate ? formatINR(estimate.exchange_txn) : "—"}</div></div>
            <div><span className="text-[11px] text-muted-foreground">Stamp Duty</span><div className="tri-num font-medium">{estimate ? formatINR(estimate.stamp_duty) : "—"}</div></div>
            <div><span className="text-[11px] text-muted-foreground">SEBI Fee</span><div className="tri-num font-medium">{estimate ? formatINR(estimate.sebi_fee, 4) : "—"}</div></div>
            <div><span className="text-[11px] text-muted-foreground">GST (18%)</span><div className="tri-num font-medium">{estimate ? formatINR(estimate.gst) : "—"}</div></div>
            <div><span className="text-[11px] text-[#FF5A1F]">Total Charges</span><div className="tri-num font-semibold text-foreground">{estimate ? formatINR(estimate.total) : "—"}</div></div>
            <div><span className="text-[11px] text-[#FF5A1F]">Est. Margin</span><div className="tri-num font-semibold text-foreground">{estimate ? formatINR(estimate.margin, 0) : "—"}</div></div>
          </div>
        </section>
      </div>

      {/* Core M3B Trading Workflows: Paper Order Ticket & Honest NSE Option Chain */}
      <PaperTradingPanel />
      <OptionChainPanel />

      {/* Brokers & Starter Prompts */}
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="tri-panel min-w-0 space-y-2.5 p-4">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-emerald-500" />
            <h2 className="text-sm font-semibold tracking-tight text-foreground">Indian Broker Readiness</h2>
          </div>
          <div className="divide-y divide-border/50 text-xs">
            {brokers.map((b) => (
              <div
                key={b.id}
                className="flex flex-col items-start gap-1.5 py-2.5 sm:flex-row sm:items-center sm:justify-between sm:gap-3"
              >
                <div className="min-w-0 flex-1">
                  <div className="text-sm font-medium text-foreground">{b.name}</div>
                  <div className="tri-num break-all text-[11px] text-muted-foreground">
                    {b.env_vars.length > 0 ? b.env_vars.join(", ") : "Built-in (Simulated · Paper Mode)"}
                  </div>
                </div>
                <span
                  className={
                    b.id === "paper"
                      ? "shrink-0 whitespace-nowrap rounded-full border border-[#FF5A1F]/40 bg-[#FF5A1F]/15 px-2.5 py-0.5 text-[11px] font-medium text-[#FF5A1F]"
                      : "shrink-0 whitespace-nowrap rounded-full border border-border/70 bg-background px-2.5 py-0.5 text-[11px] text-muted-foreground"
                  }
                >
                  {b.id === "paper" ? "Default Active" : b.live_supported ? "Adapter Ready" : "Config Ready"}
                </span>
              </div>
            ))}
          </div>
        </section>

        <section className="tri-panel min-w-0 space-y-2.5 p-4">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-sm font-semibold tracking-tight text-foreground">Starter AI Workflows (India)</h2>
            <span className="text-[11px] text-muted-foreground">Copy or launch in Copilot</span>
          </div>
          <div className="space-y-2">
            {STARTER_PROMPTS.map((item) => {
              const isCopied = copiedPrompt === item.title;
              return (
                <div
                  key={item.title}
                  className="flex flex-col gap-2 rounded-lg border border-border/60 bg-background/70 p-2.5 transition-colors hover:border-[#FF5A1F]/45 sm:flex-row sm:items-start sm:justify-between sm:gap-3"
                >
                  <div className="min-w-0">
                    <div className="text-xs font-semibold text-foreground">{item.title}</div>
                    <p className="mt-0.5 text-[11px] leading-relaxed text-muted-foreground">{item.prompt}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-1.5">
                    <button
                      type="button"
                      onClick={() => navigate("/", { state: { paperDraft: item.prompt } })}
                      className="inline-flex items-center gap-1 rounded bg-[#FF5A1F] px-2 py-1 text-[10px] font-semibold text-white transition-colors hover:bg-[#FF733D]"
                    >
                      <ExternalLink className="h-3 w-3" />
                      Launch
                    </button>
                    <button
                      type="button"
                      onClick={() => handleCopyPrompt(item.title, item.prompt)}
                      aria-label={`Copy ${item.title}`}
                      className="inline-flex items-center gap-1 rounded border border-border/70 bg-card px-2 py-1 text-[10px] font-medium text-muted-foreground hover:border-[#FF5A1F]/40 hover:text-foreground"
                    >
                      {isCopied ? (
                        <>
                          <Check className="h-3 w-3 text-emerald-500" />
                          Copied
                        </>
                      ) : (
                        <>
                          <Copy className="h-3 w-3" />
                          Copy
                        </>
                      )}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      </div>

      <p className="text-center text-xs text-muted-foreground">
        Triangle is for quantitative research, backtesting, and education — not SEBI-registered investment advice.
        Verify current NSE lot sizes and statutory rates against your broker schedule.
      </p>
    </div>
  );
}
