import { useEffect, useRef, useState } from "react";
import type { ECharts } from "echarts";
import { AlertTriangle, BarChart3, Upload, X } from "lucide-react";
import { toast } from "sonner";
import {
  triangleApi,
  type TriangleOptionChainStatus,
  type TriangleOptionRowInput,
  type TriangleOptionsAnalyticsResponse,
} from "@/lib/triangleApi";
import { formatINR } from "@/lib/india";
import {
  TRIANGLE_BAR_GRADIENT,
  TRIANGLE_COLORS,
  buildTriangleChartBase,
} from "@/lib/echartsTriangleTheme";

interface ParsedChainSnapshot {
  underlying: string;
  spot_price: number;
  rows: TriangleOptionRowInput[];
  fileName: string;
}

function parseCsvRows(text: string): TriangleOptionRowInput[] {
  const lines = text
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean);
  if (lines.length < 2) {
    throw new Error("CSV must include a header row and at least one strike row.");
  }
  const headers = lines[0].split(",").map((h) => h.trim().toLowerCase());
  const idx = (name: string) => headers.indexOf(name);
  const strikeIdx = idx("strike");
  if (strikeIdx < 0) {
    throw new Error("CSV header must include a 'strike' column.");
  }
  const num = (cols: string[], colIdx: number) => {
    if (colIdx < 0 || cols[colIdx] === undefined || cols[colIdx].trim() === "") return 0;
    const val = Number(cols[colIdx].trim());
    if (!Number.isFinite(val) || val < 0) {
      throw new Error("CSV contains an invalid negative or non-numeric value.");
    }
    return val;
  };
  return lines.slice(1).map((line) => {
    const cols = line.split(",");
    const strike = num(cols, strikeIdx);
    if (strike <= 0) throw new Error("All strike prices must be greater than 0.");
    return {
      strike,
      call_oi: Math.round(num(cols, idx("call_oi"))),
      put_oi: Math.round(num(cols, idx("put_oi"))),
      call_volume: Math.round(num(cols, idx("call_volume"))),
      put_volume: Math.round(num(cols, idx("put_volume"))),
      call_ltp: num(cols, idx("call_ltp")),
      put_ltp: num(cols, idx("put_ltp")),
    };
  });
}

export function OptionChainPanel() {
  const [status, setStatus] = useState<TriangleOptionChainStatus | null>(null);
  const [underlying, setUnderlying] = useState("NIFTY");
  const [spotPrice, setSpotPrice] = useState("24500");
  const [snapshot, setSnapshot] = useState<ParsedChainSnapshot | null>(null);
  const [analytics, setAnalytics] = useState<TriangleOptionsAnalyticsResponse | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);
  const chartRef = useRef<HTMLDivElement>(null);
  const chartInstance = useRef<ECharts | null>(null);

  useEffect(() => {
    const ctrl = new AbortController();
    triangleApi
      .getOptionChainStatus(ctrl.signal)
      .then(setStatus)
      .catch(() => {
        setStatus({
          status: "broker_not_configured",
          is_live: false,
          source: "none",
          message: "Broker Not Configured — unable to reach status endpoint.",
          required_env_vars: ["DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN"],
        });
      });
    return () => ctrl.abort();
  }, []);

  useEffect(() => {
    if (!chartRef.current || !snapshot || snapshot.rows.length === 0) return;
    let cancelled = false;
    const onResize = () => chartInstance.current?.resize();

    void import("echarts").then((echarts) => {
      if (cancelled || !chartRef.current) return;
      if (!chartInstance.current) {
        chartInstance.current = echarts.init(chartRef.current);
      }
      const base = buildTriangleChartBase();
      const sorted = [...snapshot.rows].sort((a, b) => a.strike - b.strike);
      chartInstance.current.setOption({
        ...base,
        legend: {
          top: 0,
          right: 8,
          textStyle: { color: TRIANGLE_COLORS.textSecondary, fontSize: 11 },
        },
        xAxis: {
          ...base.xAxis,
          type: "category",
          data: sorted.map((r) => String(r.strike)),
        },
        yAxis: {
          ...base.yAxis,
          type: "value",
        },
        series: [
          {
            name: "Call OI",
            type: "bar",
            data: sorted.map((r) => r.call_oi),
            itemStyle: { color: TRIANGLE_COLORS.baselineBar, borderRadius: [3, 3, 0, 0] },
          },
          {
            name: "Put OI",
            type: "bar",
            data: sorted.map((r) => r.put_oi),
            itemStyle: { color: TRIANGLE_BAR_GRADIENT, borderRadius: [3, 3, 0, 0] },
          },
        ],
      });
      window.addEventListener("resize", onResize);
    });

    return () => {
      cancelled = true;
      window.removeEventListener("resize", onResize);
    };
  }, [snapshot]);

  useEffect(() => {
    return () => {
      chartInstance.current?.dispose();
      chartInstance.current = null;
    };
  }, []);

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setUploadError(null);
    setLoading(true);
    try {
      const text = await file.text();
      let parsedUnderlying = underlying.trim().toUpperCase() || "NIFTY";
      let parsedSpot = Number(spotPrice);
      let rows: TriangleOptionRowInput[];

      if (file.name.toLowerCase().endsWith(".json")) {
        const raw = JSON.parse(text) as {
          underlying?: string;
          spot_price?: number;
          rows?: TriangleOptionRowInput[];
        };
        if (!Array.isArray(raw.rows) || raw.rows.length === 0) {
          throw new Error("JSON snapshot must contain a non-empty 'rows' array.");
        }
        if (typeof raw.underlying === "string" && raw.underlying.trim()) {
          parsedUnderlying = raw.underlying.trim().toUpperCase();
        }
        if (typeof raw.spot_price === "number" && raw.spot_price > 0) {
          parsedSpot = raw.spot_price;
        }
        rows = raw.rows;
      } else if (file.name.toLowerCase().endsWith(".csv")) {
        rows = parseCsvRows(text);
      } else {
        throw new Error("Unsupported file type. Upload a .json or .csv snapshot.");
      }

      if (!Number.isFinite(parsedSpot) || parsedSpot <= 0) {
        throw new Error("Enter a valid Spot Price (> 0) before uploading a CSV snapshot.");
      }
      if (rows.length > 500) {
        throw new Error("Snapshot exceeds the 500-strike limit.");
      }

      const result = await triangleApi.analyzeOptionsChain({
        underlying: parsedUnderlying,
        spot_price: parsedSpot,
        rows,
      });

      setUnderlying(parsedUnderlying);
      setSpotPrice(String(parsedSpot));
      setSnapshot({ underlying: parsedUnderlying, spot_price: parsedSpot, rows, fileName: file.name });
      setAnalytics(result);
      toast.success(`Loaded snapshot: ${file.name} (${rows.length} strikes)`);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Failed to parse option-chain snapshot.";
      setUploadError(msg);
      setSnapshot(null);
      setAnalytics(null);
    } finally {
      setLoading(false);
    }
  };

  const clearSnapshot = () => {
    setSnapshot(null);
    setAnalytics(null);
    setUploadError(null);
    chartInstance.current?.dispose();
    chartInstance.current = null;
  };

  return (
    <section className="tri-panel min-w-0 space-y-3 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <BarChart3 className="h-4 w-4 text-[#FF5A1F]" />
          <h2 className="text-sm font-semibold tracking-tight text-foreground">
            NSE / NFO Option Chain
          </h2>
        </div>

        {snapshot ? (
          <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-500/40 bg-amber-500/15 px-2.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider text-amber-400">
            <AlertTriangle className="h-3 w-3" />
            Uploaded Snapshot · Not Live
          </span>
        ) : (
          <span className="inline-flex items-center gap-1.5 rounded-full border border-border/80 bg-background px-2.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
            {status?.status === "configured" ? "Configured · Verify Freshness" : "Broker Not Configured"}
          </span>
        )}
      </div>

      {!snapshot && (
        <div className="rounded-lg border border-border/60 bg-background/70 p-3 text-xs text-muted-foreground">
          <div className="font-medium text-foreground">
            {status?.status === "configured"
              ? "Live Dhan HQ v2 credentials detected"
              : "Broker Not Configured — No Live Feed Connected"}
          </div>
          <p className="mt-1 leading-relaxed">
            {status?.message ??
              "Triangle never fabricates option prices, OI, PCR, or Max Pain. Configure Dhan HQ v2 credentials or upload a verified CSV/JSON chain snapshot below."}
          </p>
        </div>
      )}

      {/* Snapshot Upload Controls */}
      <div className="flex flex-wrap items-end gap-2.5">
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Underlying</span>
          <input
            type="text"
            value={underlying}
            onChange={(e) => setUnderlying(e.target.value.toUpperCase())}
            className="tri-num w-28 rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
          />
        </label>
        <label className="space-y-1 text-[11px] text-muted-foreground">
          <span>Spot Price (₹)</span>
          <input
            type="number"
            min={1}
            value={spotPrice}
            onChange={(e) => setSpotPrice(e.target.value)}
            className="tri-num w-28 rounded-md border border-border bg-background px-2 py-1.5 text-xs text-foreground"
          />
        </label>
        <input
          ref={fileRef}
          type="file"
          accept=".csv,.json"
          className="hidden"
          onChange={handleFileChange}
        />
        <button
          type="button"
          disabled={loading}
          onClick={() => fileRef.current?.click()}
          className="inline-flex items-center gap-1.5 rounded-md bg-[#FF5A1F] px-3 py-1.5 text-xs font-semibold text-white transition-colors hover:bg-[#FF733D] disabled:opacity-50"
        >
          <Upload className="h-3.5 w-3.5" />
          {loading ? "Analyzing..." : "Upload CSV / JSON Snapshot"}
        </button>
        {snapshot && (
          <button
            type="button"
            onClick={clearSnapshot}
            className="inline-flex items-center gap-1 rounded-md border border-border bg-background px-2.5 py-1.5 text-xs text-muted-foreground hover:text-foreground"
          >
            <X className="h-3.5 w-3.5" />
            Clear ({snapshot.fileName})
          </button>
        )}
      </div>

      <p className="text-[11px] text-muted-foreground">
        CSV columns: <code className="tri-num">strike,call_oi,put_oi,call_ltp,put_ltp</code> · JSON shape:{" "}
        <code className="tri-num">{"{ underlying, spot_price, rows: [...] }"}</code>
      </p>

      {uploadError && (
        <p
          role="alert"
          className="rounded-md border border-amber-500/40 bg-amber-500/10 px-2.5 py-1.5 text-xs font-medium text-amber-400"
        >
          {uploadError}
        </p>
      )}

      {analytics && snapshot && (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2 rounded-lg border border-border/60 bg-background/70 p-2.5 text-xs sm:grid-cols-5">
            <div>
              <span className="text-[10px] uppercase text-muted-foreground">PCR (OI)</span>
              <div className="tri-num font-semibold text-foreground">
                {analytics.pcr_oi !== null ? analytics.pcr_oi.toFixed(2) : "—"}
              </div>
            </div>
            <div>
              <span className="text-[10px] uppercase text-muted-foreground">Max Pain</span>
              <div className="tri-num font-semibold text-[#FF5A1F]">
                {formatINR(analytics.max_pain_strike, 0)}
              </div>
            </div>
            <div>
              <span className="text-[10px] uppercase text-muted-foreground">ATM Straddle</span>
              <div className="tri-num font-semibold text-foreground">
                {formatINR(analytics.atm_straddle_price)}
              </div>
            </div>
            <div>
              <span className="text-[10px] uppercase text-muted-foreground">Support</span>
              <div className="tri-num font-semibold text-emerald-400">
                {formatINR(analytics.support_strike, 0)}
              </div>
            </div>
            <div>
              <span className="text-[10px] uppercase text-muted-foreground">Resistance</span>
              <div className="tri-num font-semibold text-red-400">
                {formatINR(analytics.resistance_strike, 0)}
              </div>
            </div>
          </div>

          <div ref={chartRef} className="h-56 w-full rounded-lg border border-border/60 bg-background/50 p-2" />

          <div className="overflow-x-auto rounded-lg border border-border/60">
            <table className="w-full text-left text-xs">
              <thead className="bg-background/80 text-[10px] uppercase tracking-wider text-muted-foreground">
                <tr>
                  <th className="px-2.5 py-2">Call OI</th>
                  <th className="px-2.5 py-2">Call LTP</th>
                  <th className="px-2.5 py-2 text-center text-[#FF5A1F]">Strike</th>
                  <th className="px-2.5 py-2 text-right">Put LTP</th>
                  <th className="px-2.5 py-2 text-right">Put OI</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/40">
                {[...snapshot.rows]
                  .sort((a, b) => a.strike - b.strike)
                  .slice(0, 15)
                  .map((r) => (
                    <tr key={r.strike} className="hover:bg-muted/30">
                      <td className="tri-num px-2.5 py-1.5 text-muted-foreground">
                        {r.call_oi.toLocaleString("en-IN")}
                      </td>
                      <td className="tri-num px-2.5 py-1.5">{formatINR(r.call_ltp ?? 0)}</td>
                      <td className="tri-num px-2.5 py-1.5 text-center font-semibold text-foreground">
                        {r.strike.toLocaleString("en-IN")}
                      </td>
                      <td className="tri-num px-2.5 py-1.5 text-right">{formatINR(r.put_ltp ?? 0)}</td>
                      <td className="tri-num px-2.5 py-1.5 text-right text-muted-foreground">
                        {r.put_oi.toLocaleString("en-IN")}
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </section>
  );
}
