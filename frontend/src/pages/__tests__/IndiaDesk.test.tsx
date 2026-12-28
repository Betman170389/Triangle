import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { IndiaDesk } from "@/pages/IndiaDesk";

const mockToastSuccess = vi.fn();
const mockToastError = vi.fn();

vi.mock("sonner", () => ({
  toast: {
    success: (...args: unknown[]) => mockToastSuccess(...args),
    error: (...args: unknown[]) => mockToastError(...args),
  },
}));

vi.mock("@/lib/triangleApi", () => ({
  triangleApi: {
    getMarketStatus: vi.fn().mockRejectedValue(new Error("offline")),
    getMonthlyExpiry: vi.fn().mockRejectedValue(new Error("offline")),
    getBrokers: vi.fn().mockRejectedValue(new Error("offline")),
    calculateFNOCharges: vi.fn().mockRejectedValue(new Error("offline")),
    estimateMargin: vi.fn().mockRejectedValue(new Error("offline")),
  },
}));

describe("IndiaDesk", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("rejects invalid ticker symbols instead of blindly appending .NS", () => {
    render(<IndiaDesk />);
    const input = screen.getByPlaceholderText("RELIANCE, TCS, BANKNIFTY...");
    fireEvent.change(input, { target: { value: "!!!@@@" } });

    expect(screen.queryByText("!!!@@@.NS")).not.toBeInTheDocument();
    expect(screen.getByRole("alert")).toHaveTextContent("Invalid symbol");
  });

  it("blocks negative order price and zero lots without showing negative charges or -₹0.00", () => {
    render(<IndiaDesk />);
    const priceInput = screen.getByLabelText("Order Price (₹)");
    fireEvent.change(priceInput, { target: { value: "-100" } });

    expect(screen.getByRole("alert")).toHaveTextContent("Order price must be greater than ₹0.");
    expect(screen.queryByText(/-₹/)).not.toBeInTheDocument();

    const lotsInput = screen.getByLabelText(/Lots \(/);
    fireEvent.change(lotsInput, { target: { value: "0" } });
    expect(screen.getByRole("alert")).toHaveTextContent("Lots must be a whole number of at least 1.");
    expect(screen.queryByText(/-₹/)).not.toBeInTheDocument();
  });

  it("makes Starter AI Workflow cards interactive copy buttons", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, { clipboard: { writeText } });

    render(<IndiaDesk />);
    const cardBtn = screen.getByRole("button", { name: /NIFTY 50 Momentum Backtest/i });
    fireEvent.click(cardBtn);

    await waitFor(() => {
      expect(writeText).toHaveBeenCalledTimes(1);
    });
    expect(mockToastSuccess).toHaveBeenCalled();
  });
});
