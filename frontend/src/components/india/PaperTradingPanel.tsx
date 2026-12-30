import { useEffect, useState } from "react";
import { RefreshCw, ShieldAlert } from "lucide-react";
import { toast } from "sonner";
import {
  triangleApi,
  type TrianglePaperState,
} from "@/lib/triangleApi";
import { formatINR } from "@/lib/india";
import { ConfirmDialog } from "@/components/common/ConfirmDialog";

export function PaperTradingPanel() {
  const [state, setState] = useState<TrianglePaperState | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [resetOpen, setResetOpen] = useState(false);

  const [symbol, setSymbol] = useState("RELIANCE.NS");
  const [exchange, setExchange] = useState<"NSE" | "BSE" | "NFO">("NSE");
  const [segment, setSegment] = useState<"EQ" | "FUT" | "OPT">("EQ");
  const [side, setSide] = useState<"BUY" | "SELL">("BUY");
  const [quantity, setQuantity] = useState("10");
  const [price, setPrice] = useState("2500");
  const [product, setProduct] = useState<"CNC" | "MIS" | "NRML">("CNC");
  const [reasoning, setReasoning] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadState = async () => {
    setLoading(true);
    setError(null);
    try {
      const next = await triangleApi.getPaperState();
      setState(next);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load PAPER account state.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadState();
  }, []);

  const submitOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    const qtyNum = Number(quantity);
    const priceNum = Number(price);
    if (!symbol.trim()) {
      setError("Enter a valid symbol (e.g. RELIANCE.NS).");
      return;
    }
    if (!Number.isInteger(qtyNum) || qtyNum <= 0) {
      setError("Quantity must be a positive whole number.");
      return;
    }
    if (!Number.isFinite(priceNum) || priceNum <= 0) {
      setError("Price must be greater than ₹0.");
      return;
    }
    setSubmitting(true);
    try {
      const clientOrderId = `paper-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      const res = await triangleApi.placePaperOrder({
        symbol: symbol.trim().toUpperCase(),
        exchange,
        segment,
        side,
        quantity: qtyNum,
        price: priceNum,
        product,
        reasoning: reasoning.trim(),
        client_order_id: clientOrderId,
      });
      setState(res.state);
      setReasoning("");
      toast.success(
        `PAPER ${res.fill.side} filled: ${res.fill.quantity} × ${res.fill.symbol} @ ${formatINR(res.fill.price)}`,
      );
    } catch (err) {
      const msg = err instanceof Error ? err.message : "PAPER order rejected.";
      setError(msg);
      toast.error(msg);
      void loadState();
    } finally {
      setSubmitting(false);
    }
  };

  const handleSquareOff = async (posSymbol: string, posExchange: string, posSegment: string, qty: number, avgPrice: number) => {
    setError(null);
    setSubmitting(true);
    try {
      const res = await triangleApi.placePaperOrder({
        symbol: posSymbol,
        exchange: posExchange as "NSE" | "BSE" | "NFO",
        segment: posSegment as "EQ" | "FUT" | "OPT",
        side: qty > 0 ? "SELL" : "BUY",
        quantity: Math.abs(qty),
        price: avgPrice > 0 ? avgPrice : 1,
        product: posSegment === "EQ" ? "CNC" : "NRML",
        reasoning: "PAPER square-off",
        client_order_id: `sqoff-${Date.now()}`,
      });
      setState(res.state);
      toast.success(`PAPER square-off submitted for ${posSymbol}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Square-off rejected.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleReset = async () => {
    setError(null);
    try {
      const next = await triangleApi.resetPaperAccount();
      setState(next);
      toast.success("PAPER account reset to ₹10,00,000 simulated cash.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reset PAPER account.");
    }
  };

  const orderValue = (Number(quantity) || 0) * (Number(price) || 0);
  const maxCap = state?.max_order_value_inr ?? 500_000;
  const openPositions = state?.positions.filter((p) => p.quantity !== 0) ?? [];

  return (
    <section className="tri-panel min-w-0 space-y-3 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <span className="rounded bg-[#FF5A1F] px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-white">
            PAPER · SIMULATED
          </span>
          <h2 className="text-sm font-semibold tracking-tight text-foreground">
            Paper Order Ticket &amp; Blotter
          </h2>
        </div>
        <div className="flex items-center gap-2 text-[11px] text-muted-foreground">
          <span className="tri-num">
            Cap: {formatINR(maxCap, 0)}
          </span>
          <button
            type="button"
            onClick={() => void loadState()}
            className="inline-flex items-center gap-1 rounded border border-border bg-background px-2 py-1 text-[11px] hover:text-foreground"
            disabled={loading}
          >
            <RefreshCw className={`h-3 w-3 ${loading ? "animate-spin" : ""}`} />
            Refresh
          </button>
          <button
            type="button"
            onClick={() => setResetOpen(true)}
            className="rounded border border-border bg-background px-2 py-1 text-[11px] text-muted-foreground hover:text-foreground"
          >
            Reset
          </button>
        </div>
      </div>

      <p className="flex items-start gap-1.5 text-[11px] leading-relaxed text-muted-foreground">
        <ShieldAlert className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#FF5A1F]" />
        <span>
          Simulated ledger only — <strong className="text-foreground">never</strong> routes to real exchanges. All safety limits enforced by backend.
        </span>
      </p>

      {/* Account Snapshot */}
      <div className="grid grid-cols-2 gap-2 rounded-lg border border-border/60 bg-background/70 p-2.5 text-xs sm:grid-cols-3">
        <div>
          <span className="text-[10px] uppercase text-muted-foreground">Simulated Cash</span>
          <div className="tri-num font-semibold text-foreground">
            {state ? formatINR(state.cash_inr) : "—"}
          </div>
        </div>
        <div>
          <span className="text-[10px] uppercase text-muted-foreground">Open Positions</span>
          <div className="tri-num font-semibold text-foreground">{openPositions.length}</div>
        </div>
        <div>
          <span className="text-[10px] uppercase text-muted-foreground">Est. Order Value</span>
          <div
            className={`tri-num font-semibold ${orderValue > maxCap ? "text-red-400" : "text-foreground"}`}
          >
            {orderValue > 0 ? formatINR(orderValue, 0) : "—"}
          </div>
        </div>
      </div>

      {/* Order Form */}
      <form onSubmit={submitOrder} className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Symbol</span>
          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            className="tri-num w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
          />
        </label>
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Exchange / Seg</span>
          <div className="flex gap-1">
            <select
              value={exchange}
              onChange={(e) => setExchange(e.target.value as "NSE" | "BSE" | "NFO")}
              className="w-1/2 rounded-md border border-border bg-background px-1.5 py-1.5 text-xs text-foreground"
            >
              <option value="NSE">NSE</option>
              <option value="BSE">BSE</option>
              <option value="NFO">NFO</option>
            </select>
            <select
              value={segment}
              onChange={(e) => setSegment(e.target.value as "EQ" | "FUT" | "OPT")}
              className="w-1/2 rounded-md border border-border bg-background px-1.5 py-1.5 text-xs text-foreground"
            >
              <option value="EQ">EQ</option>
              <option value="FUT">FUT</option>
              <option value="OPT">OPT</option>
            </select>
          </div>
        </label>
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Side</span>
          <select
            value={side}
            onChange={(e) => setSide(e.target.value as "BUY" | "SELL")}
            className="w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
          >
            <option value="BUY">BUY (PAPER)</option>
            <option value="SELL">SELL (PAPER)</option>
          </select>
        </label>
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Product</span>
          <select
            value={product}
            onChange={(e) => setProduct(e.target.value as "CNC" | "MIS" | "NRML")}
            className="w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
          >
            <option value="CNC">CNC</option>
            <option value="MIS">MIS</option>
            <option value="NRML">NRML</option>
          </select>
        </label>
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Quantity</span>
          <input
            type="number"
            min={1}
            step={1}
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
            className="tri-num w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
          />
        </label>
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Limit Price (₹)</span>
          <input
            type="number"
            min={0.05}
            step={0.05}
            value={price}
            onChange={(e) => setPrice(e.target.value)}
            className="tri-num w-full rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
          />
        </label>
        <label className="col-span-2 space-y-1 text-[11px] text-muted-foreground">
          <span>Trade Note (Optional)</span>
          <div className="flex gap-2">
            <input
              type="text"
              value={reasoning}
              onChange={(e) => setReasoning(e.target.value)}
              placeholder="e.g. Breakout setup"
              className="min-w-0 flex-1 rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
            />
            <button
              type="submit"
              disabled={submitting}
              className="shrink-0 rounded-md bg-[#FF5A1F] px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#FF733D] disabled:opacity-50"
            >
              {submitting ? "Sending..." : `Place PAPER ${side}`}
            </button>
          </div>
        </label>
      </form>

      {error && (
        <p
          role="alert"
          className="rounded-md border border-amber-500/40 bg-amber-500/10 px-2.5 py-1.5 text-xs font-medium text-amber-400"
        >
          {error}
        </p>
      )}

      {/* Positions & Fills */}
      <div className="space-y-2">
        <div className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground">
          Open PAPER Positions ({openPositions.length})
        </div>
        {openPositions.length === 0 ? (
          <div className="rounded-lg border border-dashed border-border/60 px-3 py-2.5 text-xs text-muted-foreground">
            No open PAPER positions yet.
          </div>
        ) : (
          <div className="overflow-x-auto rounded-lg border border-border/60">
            <table className="w-full text-left text-xs">
              <thead className="bg-background/80 text-[10px] uppercase text-muted-foreground">
                <tr>
                  <th className="px-2.5 py-1.5">Symbol</th>
                  <th className="px-2.5 py-1.5 text-right">Qty</th>
                  <th className="px-2.5 py-1.5 text-right">Avg Price</th>
                  <th className="px-2.5 py-1.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/40">
                {openPositions.map((p) => (
                  <tr key={p.symbol}>
                    <td className="tri-num px-2.5 py-1.5 font-medium">{p.symbol}</td>
                    <td className="tri-num px-2.5 py-1.5 text-right">{p.quantity}</td>
                    <td className="tri-num px-2.5 py-1.5 text-right">{formatINR(p.avg_price)}</td>
                    <td className="px-2.5 py-1.5 text-right">
                      <button
                        type="button"
                        disabled={submitting}
                        onClick={() =>
                          void handleSquareOff(p.symbol, p.exchange, p.segment, p.quantity, p.avg_price)
                        }
                        className="rounded border border-border px-2 py-0.5 text-[11px] hover:border-[#FF5A1F]/50 hover:text-[#FF5A1F]"
                      >
                        Square Off
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <ConfirmDialog
        open={resetOpen}
        title="Reset simulated PAPER account?"
        description="This clears all open PAPER positions, fills, and audit log entries and resets simulated cash to ₹10,00,000. This cannot be undone."
        confirmLabel="Reset PAPER Account"
        cancelLabel="Cancel"
        tone="destructive"
        initialFocus="cancel"
        onCancel={() => setResetOpen(false)}
        onConfirm={() => {
          setResetOpen(false);
          void handleReset();
        }}
      />
    </section>
  );
}
