import { ISSUE_CATEGORIES } from "../types/issue";
import type { IssueListFilters } from "../services/issueService";

const SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];
const PRIORITIES = ["P1", "P2", "P3", "P4"];
const STATUSES = [
  "REPORTED",
  "AI_TRIAGED",
  "NEEDS_REVIEW",
  "ASSIGNED",
  "ACKNOWLEDGED",
  "IN_PROGRESS",
  "RESOLVED",
  "VERIFIED",
  "CLOSED",
  "REOPENED",
];
const SLA_STATUSES = ["ON_TIME", "AT_RISK", "BREACHED"];

export function FilterPanel({
  filters,
  onChange,
}: {
  filters: IssueListFilters;
  onChange: (filters: IssueListFilters) => void;
}) {
  const update = (key: keyof IssueListFilters, value: string) => {
    onChange({ ...filters, [key]: value || undefined });
  };

  return (
    <div className="flex flex-wrap gap-2 rounded-lg border border-gray-200 bg-white p-3">
      <input
        type="text"
        placeholder="Search title, description, or CIVIC ID..."
        value={filters.search ?? ""}
        onChange={(e) => update("search", e.target.value)}
        className="min-w-[200px] flex-1 rounded-md border border-gray-300 px-3 py-1.5 text-sm focus:border-civic-500 focus:outline-none focus:ring-1 focus:ring-civic-500"
      />
      <select
        value={filters.category ?? ""}
        onChange={(e) => update("category", e.target.value)}
        className="rounded-md border border-gray-300 px-2 py-1.5 text-sm"
      >
        <option value="">All Categories</option>
        {ISSUE_CATEGORIES.map((c) => (
          <option key={c.value} value={c.value}>
            {c.label}
          </option>
        ))}
      </select>
      <select
        value={filters.severity ?? ""}
        onChange={(e) => update("severity", e.target.value)}
        className="rounded-md border border-gray-300 px-2 py-1.5 text-sm"
      >
        <option value="">All Severities</option>
        {SEVERITIES.map((s) => (
          <option key={s} value={s}>
            {s}
          </option>
        ))}
      </select>
      <select
        value={filters.status ?? ""}
        onChange={(e) => update("status", e.target.value)}
        className="rounded-md border border-gray-300 px-2 py-1.5 text-sm"
      >
        <option value="">All Statuses</option>
        {STATUSES.map((s) => (
          <option key={s} value={s}>
            {s.replaceAll("_", " ")}
          </option>
        ))}
      </select>
      <select
        value={filters.priority ?? ""}
        onChange={(e) => update("priority", e.target.value)}
        className="rounded-md border border-gray-300 px-2 py-1.5 text-sm"
      >
        <option value="">All Priorities</option>
        {PRIORITIES.map((p) => (
          <option key={p} value={p}>
            {p}
          </option>
        ))}
      </select>
      <select
        value={filters.sla_status ?? ""}
        onChange={(e) => update("sla_status", e.target.value)}
        className="rounded-md border border-gray-300 px-2 py-1.5 text-sm"
      >
        <option value="">All SLA States</option>
        {SLA_STATUSES.map((s) => (
          <option key={s} value={s}>
            {s.replaceAll("_", " ")}
          </option>
        ))}
      </select>
    </div>
  );
}
