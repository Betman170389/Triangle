/**
 * Shared ECharts theme preset for Triangle's Obsidian + Electric Orange
 * trading-terminal visualizations (payoff curves, OI bars, equity curves).
 */

export const TRIANGLE_COLORS = {
  canvas: "#060608",
  surface: "#101014",
  elevated: "#16161B",
  inset: "#0B0B0E",
  borderSubtle: "rgba(255, 255, 255, 0.08)",
  borderStrong: "rgba(255, 255, 255, 0.14)",
  orange: "#FF5A1F",
  orangeLight: "#FF8C52",
  orangeSoft: "rgba(255, 90, 31, 0.14)",
  textPrimary: "#FAFAFA",
  textSecondary: "#A1A1AA",
  textMuted: "#71717A",
  gain: "#10B981",
  loss: "#EF4444",
  warn: "#F59E0B",
  baselineBar: "#26262E",
} as const;

export const TRIANGLE_BAR_GRADIENT = {
  type: "linear" as const,
  x: 0,
  y: 0,
  x2: 0,
  y2: 1,
  colorStops: [
    { offset: 0, color: TRIANGLE_COLORS.orangeLight },
    { offset: 0.45, color: TRIANGLE_COLORS.orange },
    { offset: 1, color: "#1A1210" },
  ],
};

export const TRIANGLE_AREA_GRADIENT = {
  type: "linear" as const,
  x: 0,
  y: 0,
  x2: 0,
  y2: 1,
  colorStops: [
    { offset: 0, color: "rgba(255, 90, 31, 0.28)" },
    { offset: 1, color: "rgba(255, 90, 31, 0.0)" },
  ],
};

/**
 * Returns base ECharts axis/tooltip/grid options styled for Triangle dark cards.
 */
export function buildTriangleChartBase() {
  return {
    backgroundColor: "transparent",
    textStyle: {
      fontFamily: "Inter, system-ui, sans-serif",
      color: TRIANGLE_COLORS.textSecondary,
    },
    grid: {
      left: 12,
      right: 12,
      top: 18,
      bottom: 12,
      containLabel: true,
    },
    tooltip: {
      trigger: "axis" as const,
      backgroundColor: TRIANGLE_COLORS.elevated,
      borderColor: TRIANGLE_COLORS.borderStrong,
      borderWidth: 1,
      textStyle: {
        color: TRIANGLE_COLORS.textPrimary,
        fontFamily: "JetBrains Mono, ui-monospace, monospace",
        fontSize: 12,
      },
      axisPointer: {
        lineStyle: {
          color: "rgba(255, 90, 31, 0.45)",
          type: "dashed" as const,
        },
      },
    },
    xAxis: {
      axisLine: { lineStyle: { color: TRIANGLE_COLORS.borderSubtle } },
      axisTick: { show: false },
      axisLabel: {
        color: TRIANGLE_COLORS.textMuted,
        fontFamily: "JetBrains Mono, ui-monospace, monospace",
        fontSize: 11,
      },
      splitLine: { show: false },
    },
    yAxis: {
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: TRIANGLE_COLORS.textMuted,
        fontFamily: "JetBrains Mono, ui-monospace, monospace",
        fontSize: 11,
      },
      splitLine: {
        lineStyle: {
          color: "rgba(255, 255, 255, 0.06)",
          type: "dashed" as const,
        },
      },
    },
  };
}
