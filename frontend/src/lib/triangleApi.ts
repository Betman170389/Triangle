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
};
