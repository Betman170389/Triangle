/**
 * Triangle India-only market constants and formatters (NSE, BSE & NFO).
 */

export const INDIA_DEFAULTS = {
  market: "india_equity",
  exchange: "NSE",
  benchmark: "^NSEI",
  currency: "INR",
  currencySymbol: "₹",
  locale: "en-IN",
  timezone: "Asia/Kolkata",
  preOpenStartIST: "09:00",
  preOpenEndIST: "09:15",
  marketOpenIST: "09:15",
  marketCloseIST: "15:30",
} as const;

export const NIFTY_CORE_SYMBOLS = [
  "RELIANCE.NS",
  "TCS.NS",
  "HDFCBANK.NS",
  "INFY.NS",
  "ICICIBANK.NS",
  "BHARTIARTL.NS",
  "SBIN.NS",
  "LT.NS",
  "ITC.NS",
  "KOTAKBANK.NS",
] as const;

const INDEX_ALIASES: Record<string, string> = {
  NIFTY: "^NSEI",
  NIFTY50: "^NSEI",
  "NIFTY 50": "^NSEI",
  BANKNIFTY: "^NSEBANK",
  "NIFTY BANK": "^NSEBANK",
  FINNIFTY: "NIFTY_FIN_SERVICE.NS",
  SENSEX: "^BSESN",
  INDIAVIX: "^INDIAVIX",
};

/**
 * Format a numeric value in Indian Rupees (₹) with lakh/crore grouping.
 */
export function formatINR(amount: number, decimals = 2): string {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(amount);
}

/**
 * Normalize a bare Indian stock ticker or index alias to Yahoo/Triangle format.
 */
export function normalizeIndianSymbol(
  symbol: string,
  exchange: "NSE" | "BSE" = "NSE",
): string {
  const raw = symbol.trim().toUpperCase();
  if (!raw) return "";
  if (raw in INDEX_ALIASES) return INDEX_ALIASES[raw];
  if (raw.startsWith("^") || raw.endsWith(".NS") || raw.endsWith(".BO")) {
    return raw;
  }
  return `${raw}${exchange === "BSE" ? ".BO" : ".NS"}`;
}
