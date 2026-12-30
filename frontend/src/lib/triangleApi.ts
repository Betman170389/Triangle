/**
 * Typed client for Triangle's FastAPI endpoints (/api/triangle/*).
 */

import { authHeaders } from "@/lib/apiAuth";

export interface TriangleMarketStatus {
  timestamp_ist: string;
  is_trading_day: boolean;
  is_market_open: boolean;
  is_pre_open: boolean;
  next_trading_day: string;
}

export interface TriangleFNOChargesResponse {
  turnover: number;
  brokerage: number;
  stt: number;
  exchange_txn: number;
  sebi_fee: number;
  stamp_duty: number;
  gst: number;
  total: number;
  total_formatted: string;
}

export interface TriangleMarginResponse {
  estimated_margin_inr: number;
  formatted: string;
}

export interface TriangleBrokerSpec {
  id: string;
  name: string;
  segments: string[];
  env_vars: string[];
  docs_url: string;
  live_supported: boolean;
}

export interface TriangleExpiryResponse {
  year: number;
  month: number;
  expiry: string;
}

async function fetchJSON<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(),
      ...(init?.headers ?? {}),
    },
  });
  if (!res.ok) {
    throw new Error(`API ${res.status}: ${url}`);
  }
  return res.json() as Promise<T>;
}

export const triangleApi = {
  getMarketStatus: (signal?: AbortSignal) =>
    fetchJSON<TriangleMarketStatus>("/api/triangle/market-status", { signal }),

  getMonthlyExpiry: (year: number, month: number, signal?: AbortSignal) =>
    fetchJSON<TriangleExpiryResponse>(
      `/api/triangle/expiry?year=${encodeURIComponent(year)}&month=${encodeURIComponent(month)}`,
      { signal },
    ),

  resolveSymbol: (symbol: string, exchange: "NSE" | "BSE", signal?: AbortSignal) =>
    fetchJSON<{ input: string; exchange: string; normalized: string }>(
      `/api/triangle/symbol?symbol=${encodeURIComponent(symbol)}&exchange=${encodeURIComponent(exchange)}`,
      { signal },
    ),

  calculateFNOCharges: (
    payload: {
      instrument: "FUT" | "OPT";
      side: "BUY" | "SELL";
      price: number;
      quantity: number;
      orders?: number;
    },
    signal?: AbortSignal,
  ) =>
    fetchJSON<TriangleFNOChargesResponse>("/api/triangle/fno-charges", {
      method: "POST",
      body: JSON.stringify(payload),
      signal,
    }),

  estimateMargin: (
    payload: {
      instrument: "FUT" | "OPT";
      side: "BUY" | "SELL";
      spot_price: number;
      quantity: number;
      option_premium?: number;
    },
    signal?: AbortSignal,
  ) =>
    fetchJSON<TriangleMarginResponse>("/api/triangle/margin", {
      method: "POST",
      body: JSON.stringify(payload),
      signal,
    }),

  getBrokers: (signal?: AbortSignal) =>
    fetchJSON<{ brokers: TriangleBrokerSpec[] }>("/api/triangle/brokers", { signal }),

  getOptionChainStatus: (signal?: AbortSignal) =>
    fetchJSON<TriangleOptionChainStatus>("/api/triangle/option-chain/status", { signal }),

  analyzeOptionsChain: (payload: TriangleOptionsAnalyticsPayload, signal?: AbortSignal) =>
    fetchJSON<TriangleOptionsAnalyticsResponse>("/api/triangle/options-analytics", {
      method: "POST",
      body: JSON.stringify(payload),
      signal,
    }),

  getPaperState: (signal?: AbortSignal) =>
    fetchJSON<TrianglePaperState>("/api/triangle/paper/state", { signal }),

  placePaperOrder: (payload: TrianglePaperOrderPayload, signal?: AbortSignal) =>
    fetchJSON<TrianglePaperOrderResponse>("/api/triangle/paper/orders", {
      method: "POST",
      body: JSON.stringify(payload),
      signal,
    }),

  resetPaperAccount: (signal?: AbortSignal) =>
    fetchJSON<TrianglePaperState>("/api/triangle/paper/reset", {
      method: "POST",
      signal,
    }),
};

export interface TriangleOptionChainStatus {
  status: "configured" | "broker_not_configured";
  is_live: boolean;
  source: string;
  message: string;
  required_env_vars: string[];
}

export interface TriangleOptionRowInput {
  strike: number;
  call_oi: number;
  put_oi: number;
  call_volume?: number;
  put_volume?: number;
  call_ltp?: number;
  put_ltp?: number;
}

export interface TriangleOptionsAnalyticsPayload {
  underlying: string;
  spot_price: number;
  rows: TriangleOptionRowInput[];
  expiry?: string;
}

export interface TriangleOptionsAnalyticsResponse {
  underlying: string;
  spot_price: number;
  total_call_oi: number;
  total_put_oi: number;
  pcr_oi: number | null;
  pcr_volume: number | null;
  max_pain_strike: number;
  atm_strike: number;
  atm_straddle_price: number;
  implied_move_pct: number | null;
  resistance_strike: number;
  support_strike: number;
}

export interface TrianglePaperPosition {
  symbol: string;
  exchange: string;
  segment: string;
  quantity: number;
  avg_price: number;
  realized_pnl: number;
  charges_paid: number;
}

export interface TrianglePaperFill {
  order_id: string;
  symbol: string;
  exchange: string;
  segment: string;
  side: "BUY" | "SELL";
  quantity: number;
  price: number;
  gross_value: number;
  charges: number;
  net_value: number;
  timestamp_ist: string;
}

export interface TrianglePaperAuditEntry {
  timestamp_ist: string;
  status: "FILLED" | "REJECTED";
  symbol: string;
  side: string;
  quantity: number;
  price: number;
  reason: string;
  order_id: string | null;
}

export interface TrianglePaperState {
  mode: "PAPER";
  simulated: true;
  cash_inr: number;
  max_order_value_inr: number;
  paper_mode_only: boolean;
  halted: boolean;
  positions: TrianglePaperPosition[];
  fills: TrianglePaperFill[];
  audit_log: TrianglePaperAuditEntry[];
}

export interface TrianglePaperOrderPayload {
  symbol: string;
  exchange: "NSE" | "BSE" | "NFO";
  segment: "EQ" | "FUT" | "OPT";
  side: "BUY" | "SELL";
  quantity: number;
  price: number;
  product: "CNC" | "MIS" | "NRML";
  reasoning?: string;
  client_order_id?: string;
}

export interface TrianglePaperOrderResponse {
  mode: "PAPER";
  simulated: true;
  fill: TrianglePaperFill;
  state: TrianglePaperState;
}
