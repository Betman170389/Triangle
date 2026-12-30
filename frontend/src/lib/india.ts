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

const VALID_BARE_TICKER = /^[A-Z0-9&-]+$/;
const VALID_SUFFIXED_TICKER = /^[A-Z0-9&_-]+\.(NS|BO)$/;
const VALID_INDEX_CARET = /^\^[A-Z0-9_-]+$/;

export interface SymbolValidationResult {
  valid: boolean;
  normalized: string;
  error: string | null;
}

/**
 * Format a numeric value in Indian Rupees (₹) with lakh/crore grouping.
 * Guards against IEEE 754 negative zero (-0) and non-finite values.
 */
export function formatINR(amount: number, decimals = 2): string {
  if (!Number.isFinite(amount)) return "—";
  const safe = Math.abs(amount) < 1e-12 ? 0 : amount;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(safe);
}

/**
 * Validate and normalize an Indian stock ticker or index alias to Yahoo/Triangle format.
 * Matches backend regex validation in agent/src/india_config.py.
 */
export function validateIndianSymbol(
  symbol: string,
  exchange: "NSE" | "BSE" = "NSE",
): SymbolValidationResult {
  const raw = symbol.trim().toUpperCase();
  if (!raw) {
    return { valid: false, normalized: "", error: "Enter an NSE/BSE ticker or index alias." };
  }
  if (raw in INDEX_ALIASES) {
    return { valid: true, normalized: INDEX_ALIASES[raw], error: null };
  }
  if (VALID_INDEX_CARET.test(raw) || VALID_SUFFIXED_TICKER.test(raw)) {
    return { valid: true, normalized: raw, error: null };
  }
  if (!VALID_BARE_TICKER.test(raw)) {
    return {
      valid: false,
      normalized: "",
      error: "Invalid symbol. Use letters, numbers, &, or - (e.g. RELIANCE, M&M, NIFTY 50).",
    };
  }
  return {
    valid: true,
    normalized: `${raw}${exchange === "BSE" ? ".BO" : ".NS"}`,
    error: null,
  };
}

/**
 * Normalize a bare Indian stock ticker or index alias to Yahoo/Triangle format.
 * Returns empty string for empty or invalid input.
 */
export function normalizeIndianSymbol(
  symbol: string,
  exchange: "NSE" | "BSE" = "NSE",
): string {
  return validateIndianSymbol(symbol, exchange).normalized;
}
