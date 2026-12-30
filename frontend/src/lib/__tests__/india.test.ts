import { describe, expect, it } from "vitest";
import { formatINR, normalizeIndianSymbol, validateIndianSymbol } from "@/lib/india";

describe("india utilities", () => {
  it("formats INR values with en-IN grouping and never renders -₹0.00", () => {
    expect(formatINR(281250, 0)).toBe("₹2,81,250");
    expect(formatINR(-0)).toBe("₹0.00");
    expect(formatINR(-1e-15)).toBe("₹0.00");
    expect(formatINR(Number.NaN)).toBe("—");
    expect(formatINR(Number.POSITIVE_INFINITY)).toBe("—");
  });

  it("normalizes valid NSE/BSE tickers and index aliases", () => {
    expect(validateIndianSymbol("RELIANCE", "NSE")).toEqual({
      valid: true,
      normalized: "RELIANCE.NS",
      error: null,
    });
    expect(validateIndianSymbol("tcs", "BSE")).toEqual({
      valid: true,
      normalized: "TCS.BO",
      error: null,
    });
    expect(normalizeIndianSymbol("NIFTY 50")).toBe("^NSEI");
    expect(normalizeIndianSymbol("M&M", "NSE")).toBe("M&M.NS");
    expect(normalizeIndianSymbol("BAJAJ-AUTO", "NSE")).toBe("BAJAJ-AUTO.NS");
    expect(normalizeIndianSymbol("INFY.BO", "NSE")).toBe("INFY.BO");
  });

  it("rejects empty and malformed ticker symbols", () => {
    const empty = validateIndianSymbol("   ", "NSE");
    expect(empty.valid).toBe(false);
    expect(empty.normalized).toBe("");
    expect(empty.error).toBeTruthy();

    const invalid = validateIndianSymbol("!!!@@@", "NSE");
    expect(invalid.valid).toBe(false);
    expect(invalid.normalized).toBe("");
    expect(invalid.error).toContain("Invalid symbol");

    expect(normalizeIndianSymbol("!!!@@@")).toBe("");
  });
});
