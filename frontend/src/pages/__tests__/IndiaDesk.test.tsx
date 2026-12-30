import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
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
    getOptionChainStatus: vi.fn().mockResolvedValue({
      status: "broker_not_configured",
      is_live: false,
      source: "none",
      message: "Broker Not Configured — upload a CSV/JSON snapshot.",
      required_env_vars: ["DHAN_CLIENT_ID", "DHAN_ACCESS_TOKEN"],
    }),
    analyzeOptionsChain: vi.fn(),
    getPaperState: vi.fn().mockResolvedValue({
      mode: "PAPER",
      simulated: true,
      cash_inr: 1000000,
      max_order_value_inr: 500000,
      paper_mode_only: true,
      halted: false,
      positions: [],
      fills: [],
      audit_log: [],
    }),
    placePaperOrder: vi.fn(),
    resetPaperAccount: vi.fn(),
  },
}));

function renderIndiaDesk() {
  return render(
    <MemoryRouter>
      <IndiaDesk />
    </MemoryRouter>,
  );
}

describe("IndiaDesk", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("rejects invalid ticker symbols instead of blindly appending .NS", () => {
    renderIndiaDesk();
    const input = screen.getByPlaceholderText("RELIANCE, TCS, BANKNIFTY...");
    fireEvent.change(input, { target: { value: "!!!@@@" } });

    expect(screen.queryByText("!!!@@@.NS")).not.toBeInTheDocument();
    expect(screen.getByRole("alert")).toHaveTextContent("Invalid symbol");
  });

  it("blocks negative order price and zero lots without showing negative charges or -₹0.00", () => {
    renderIndiaDesk();
    const priceInput = screen.getByLabelText("Order Price (₹)");
    fireEvent.change(priceInput, { target: { value: "-100" } });

    expect(screen.getByRole("alert")).toHaveTextContent("Order price must be greater than ₹0.");
    expect(screen.queryByText(/-₹/)).not.toBeInTheDocument();

    const lotsInput = screen.getByLabelText(/Lots \(/);
    fireEvent.change(lotsInput, { target: { value: "0" } });
    expect(screen.getByRole("alert")).toHaveTextContent("Lots must be a whole number of at least 1.");
    expect(screen.queryByText(/-₹/)).not.toBeInTheDocument();
  });

  it("shows honest Broker Not Configured and PAPER · SIMULATED labels", async () => {
    renderIndiaDesk();
    const badges = await screen.findAllByText(/Broker Not Configured/i);
    expect(badges.length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/PAPER · SIMULATED/i)).toBeInTheDocument();
    expect(screen.getByText(/Safety cap enforced: ₹5,00,000/i)).toBeInTheDocument();
  });

  it("makes Starter AI Workflow cards interactive copy & launch controls", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, { clipboard: { writeText } });

    renderIndiaDesk();
    const copyBtn = screen.getByRole("button", { name: "Copy NIFTY 50 Momentum Backtest" });
    fireEvent.click(copyBtn);

    await waitFor(() => {
      expect(writeText).toHaveBeenCalledTimes(1);
    });
    expect(mockToastSuccess).toHaveBeenCalled();
    expect(screen.getAllByRole("button", { name: /Launch/i }).length).toBeGreaterThanOrEqual(1);
  });
});
