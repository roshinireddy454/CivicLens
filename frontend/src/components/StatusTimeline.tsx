import type { IssueStatus } from "../types/issue";

const STEPS: { key: IssueStatus; label: string }[] = [
  { key: "REPORTED", label: "Reported" },
  { key: "ASSIGNED", label: "Assigned" },
  { key: "ACKNOWLEDGED", label: "Acknowledged" },
  { key: "IN_PROGRESS", label: "In Progress" },
  { key: "RESOLVED", label: "Resolved" },
  { key: "VERIFIED", label: "Verified" },
  { key: "CLOSED", label: "Closed" },
];

export function StatusTimeline({ status }: { status: IssueStatus }) {
  if (status === "NEEDS_REVIEW") {
    return (
      <p className="text-sm font-medium text-amber-700">
        This report is awaiting human review before it can be routed.
      </p>
    );
  }

  const effectiveStatus = status === "REOPENED" ? "IN_PROGRESS" : status === "AI_TRIAGED" ? "ASSIGNED" : status;
  const currentIndex = STEPS.findIndex((s) => s.key === effectiveStatus);

  return (
    <div className="space-y-1.5">
      {STEPS.map((step, index) => {
        const isDone = index < currentIndex;
        const isCurrent = index === currentIndex;
        return (
          <div key={step.key} className="flex items-center gap-2 text-sm">
            <span className={isDone ? "text-green-600" : isCurrent ? "text-civic-600" : "text-gray-300"}>
              {isDone ? "✓" : isCurrent ? "●" : "○"}
            </span>
            <span className={isCurrent ? "font-semibold text-gray-900" : isDone ? "text-gray-700" : "text-gray-400"}>
              {step.label}
              {status === "REOPENED" && step.key === "IN_PROGRESS" ? " (Reopened)" : ""}
            </span>
          </div>
        );
      })}
    </div>
  );
}
