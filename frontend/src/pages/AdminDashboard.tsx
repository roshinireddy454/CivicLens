import { useEffect, useState } from "react";

import { AdminNav } from "../components/AdminNav";
import { DashboardCard } from "../components/DashboardCard";
import { IssueCard } from "../components/IssueCard";
import { fetchAdminSummary } from "../services/adminService";
import { listMyIssues } from "../services/issueService";
import type { AdminSummary } from "../types/admin";
import type { IssueListItem } from "../types/issue";

export function AdminDashboard() {
  const [summary, setSummary] = useState<AdminSummary | null>(null);
  const [recent, setRecent] = useState<IssueListItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([fetchAdminSummary(), listMyIssues(1, 5)])
      .then(([summaryData, issuesData]) => {
        setSummary(summaryData);
        setRecent(issuesData.items);
      })
      .catch(() => setError("Failed to load admin dashboard."))
      .finally(() => setIsLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-5xl px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
      <div className="mt-4">
        <AdminNav />
      </div>

      {isLoading && <p className="mt-6 text-gray-500">Loading...</p>}
      {error && (
        <p role="alert" className="mt-6 text-red-600">
          {error}
        </p>
      )}

      {summary && (
        <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
          <DashboardCard label="Total Issues" value={summary.total_issues} />
          <DashboardCard label="AI Pending Review" value={summary.ai_pending_review} />
          <DashboardCard label="Unassigned" value={summary.unassigned_issues} />
          <DashboardCard label="SLA Breaches" value={summary.sla_breaches} />
          <DashboardCard label="High Priority (P1)" value={summary.high_priority_issues} />
        </div>
      )}

      {recent.length > 0 && (
        <div className="mt-8">
          <h2 className="text-sm font-semibold text-gray-700">Recently Reported</h2>
          <div className="mt-3 space-y-3">
            {recent.map((issue) => (
              <IssueCard key={issue.id} issue={issue} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
