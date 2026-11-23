import { Link } from "react-router-dom";

import type { IssueListItem } from "../types/issue";
import { SLABadge } from "./SLABadge";
import { StatusBadge } from "./StatusBadge";

export function IssueCard({ issue }: { issue: IssueListItem }) {
  return (
    <Link
      to={`/issues/${issue.id}`}
      className="flex gap-4 rounded-lg border border-gray-200 bg-white p-4 transition hover:border-civic-300 hover:shadow-sm"
    >
      <img
        src={issue.image_url}
        alt={issue.title}
        className="h-20 w-20 flex-shrink-0 rounded-md object-cover"
      />
      <div className="min-w-0 flex-1">
        <div className="flex items-center justify-between gap-2">
          <p className="truncate text-sm font-semibold text-gray-900">{issue.title}</p>
          <div className="flex flex-shrink-0 gap-1.5">
            <SLABadge status={issue.sla_status} />
            <StatusBadge status={issue.status} />
          </div>
        </div>
        <p className="mt-1 text-xs font-mono text-gray-500">{issue.reference_code}</p>
        <p className="mt-1 text-xs text-gray-500">
          {issue.category.replaceAll("_", " ")} &middot;{" "}
          {new Date(issue.created_at).toLocaleDateString()}
        </p>
      </div>
    </Link>
  );
}
