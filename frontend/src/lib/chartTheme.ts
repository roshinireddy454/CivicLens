// Validated reference palette (see dataviz skill). Categorical hues are assigned
// in this fixed order — never cycled or re-ordered per chart.
export const CATEGORICAL_COLORS = [
  "#2a78d6", // blue
  "#eb6834", // orange
  "#1baf7a", // aqua
  "#eda100", // yellow
  "#e87ba4", // magenta
  "#008300", // green
  "#4a3aa7", // violet
  "#e34948", // red
];

// Fixed status palette — reserved for state, never reused as a categorical series.
export const STATUS_COLORS = {
  good: "#0ca30c",
  warning: "#fab219",
  serious: "#ec835a",
  critical: "#d03b3b",
};

// Single-hue sequential ramp (light -> dark) for ordered/magnitude data.
export const SEQUENTIAL_BLUE = ["#cde2fb", "#6da7ec", "#2a78d6", "#184f95"];

export const MUTED_INK = "#898781";
export const GRIDLINE = "#e1e0d9";
export const AXIS = "#c3c2b7";
export const SECONDARY_INK = "#52514e";

export const SEVERITY_COLORS: Record<string, string> = {
  LOW: STATUS_COLORS.good,
  MEDIUM: STATUS_COLORS.warning,
  HIGH: STATUS_COLORS.serious,
  CRITICAL: STATUS_COLORS.critical,
};

// The 9th category (OTHER) folds to muted gray rather than a generated hue.
export function categoryColor(category: string, index: number): string {
  if (category === "OTHER") return MUTED_INK;
  return CATEGORICAL_COLORS[index % CATEGORICAL_COLORS.length];
}

const REPORTED_STATUSES = new Set(["REPORTED", "AI_TRIAGED", "NEEDS_REVIEW", "ASSIGNED", "ACKNOWLEDGED"]);
const IN_PROGRESS_STATUSES = new Set(["IN_PROGRESS", "REOPENED"]);

export function mapMarkerColor(status: string): string {
  if (REPORTED_STATUSES.has(status)) return CATEGORICAL_COLORS[0];
  if (IN_PROGRESS_STATUSES.has(status)) return STATUS_COLORS.warning;
  return STATUS_COLORS.good;
}
