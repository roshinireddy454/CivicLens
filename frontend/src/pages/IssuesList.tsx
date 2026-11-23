import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { AdminNav } from "../components/AdminNav";
import { FilterPanel } from "../components/FilterPanel";
import { IssueCard } from "../components/IssueCard";
import { useAuth } from "../context/AuthContext";
import { listMyIssues, type IssueListFilters } from "../services/issueService";
import type { PaginatedIssues } from "../types/issue";

const HEADING_BY_ROLE: Record<string, string> = {
  ADMIN: "All Issues",
  DEPARTMENT_OFFICER: "Department Issue Queue",
  CITIZEN: "My Reports",
};

export function IssuesList() {
  const { user } = useAuth();
  const [data, setData] = useState<PaginatedIssues | null>(null);
  const [page, setPage] = useState(1);
  const [filters, setFilters] = useState<IssueListFilters>({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const heading = (user && HEADING_BY_ROLE[user.role]) || "Issues";

  useEffect(() => {
    setIsLoading(true);
    listMyIssues(page, 10, filters)
      .then(setData)
      .catch(() => setError("Failed to load your reports."))
      .finally(() => setIsLoading(false));
  }, [page, filters]);

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1;

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      {user?.role === "ADMIN" && <AdminNav />}

      <div className="mt-4 flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">{heading}</h1>
        <Link
          to="/report"
          className="rounded-md bg-civic-600 px-4 py-2 text-sm font-semibold text-white hover:bg-civic-700"
        >
          Report an Issue
        </Link>
      </div>

      <div className="mt-4">
        <FilterPanel
          filters={filters}
          onChange={(next) => {
            setFilters(next);
            setPage(1);
          }}
        />
      </div>

      {isLoading && <p className="mt-6 text-gray-500">Loading...</p>}
      {error && (
        <p role="alert" className="mt-6 text-red-600">
          {error}
        </p>
      )}

      {!isLoading && data && data.items.length === 0 && (
        <p className="mt-6 text-gray-500">No issues match these filters.</p>
      )}

      <div className="mt-6 space-y-3">
        {data?.items.map((issue) => (
          <IssueCard key={issue.id} issue={issue} />
        ))}
      </div>

      {data && data.total > data.page_size && (
        <div className="mt-6 flex items-center justify-center gap-4">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm disabled:opacity-40"
          >
            Previous
          </button>
          <span className="text-sm text-gray-500">
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            disabled={page >= totalPages}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm disabled:opacity-40"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
