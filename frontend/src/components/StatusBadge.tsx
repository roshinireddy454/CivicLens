import type { IssueStatus } from "../types/issue";

const STATUS_STYLES: Record<IssueStatus, string> = {
  REPORTED: "bg-gray-100 text-gray-700",
  AI_TRIAGED: "bg-blue-100 text-blue-700",
  NEEDS_REVIEW: "bg-amber-100 text-amber-700",
  ASSIGNED: "bg-indigo-100 text-indigo-700",
  ACKNOWLEDGED: "bg-indigo-100 text-indigo-700",
  IN_PROGRESS: "bg-yellow-100 text-yellow-800",
  RESOLVED: "bg-green-100 text-green-700",
  VERIFIED: "bg-emerald-100 text-emerald-700",
  CLOSED: "bg-gray-200 text-gray-600",
  REOPENED: "bg-red-100 text-red-700",
};

const STATUS_LABELS: Record<IssueStatus, string> = {
  REPORTED: "Reported",
  AI_TRIAGED: "AI Triaged",
  NEEDS_REVIEW: "Needs Review",
  ASSIGNED: "Assigned",
  ACKNOWLEDGED: "Acknowledged",
  IN_PROGRESS: "In Progress",
  RESOLVED: "Resolved",
  VERIFIED: "Verified",
  CLOSED: "Closed",
  REOPENED: "Reopened",
};

export function StatusBadge({ status }: { status: IssueStatus }) {
  return (
    <span className={`inline-block rounded-full px-2.5 py-0.5 text-xs font-medium ${STATUS_STYLES[status]}`}>
      {STATUS_LABELS[status]}
    </span>
  );
}
