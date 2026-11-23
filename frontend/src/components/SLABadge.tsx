import type { SLAStatus } from "../types/issue";

const SLA_STYLES: Record<SLAStatus, string> = {
  NOT_APPLICABLE: "bg-gray-100 text-gray-500",
  ON_TIME: "bg-green-100 text-green-700",
  AT_RISK: "bg-amber-100 text-amber-700",
  BREACHED: "bg-red-100 text-red-700",
};

const SLA_LABELS: Record<SLAStatus, string> = {
  NOT_APPLICABLE: "No SLA",
  ON_TIME: "On Time",
  AT_RISK: "At Risk",
  BREACHED: "Breached",
};

export function SLABadge({ status }: { status: SLAStatus }) {
  if (status === "NOT_APPLICABLE") return null;

  return (
    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${SLA_STYLES[status]}`}>
      SLA: {SLA_LABELS[status]}
    </span>
  );
}
