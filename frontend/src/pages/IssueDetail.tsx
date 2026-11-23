import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { SLABadge } from "../components/SLABadge";
import { StatusBadge } from "../components/StatusBadge";
import { StatusTimeline } from "../components/StatusTimeline";
import { useAuth } from "../context/AuthContext";
import { listDepartments, overrideIssue } from "../services/adminService";
import { getIssueById, resolveIssue, updateIssueStatus, verifyIssue } from "../services/issueService";
import type { Department } from "../types/admin";
import { ISSUE_CATEGORIES, type Issue } from "../types/issue";

const SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];
const PRIORITIES = ["P1", "P2", "P3", "P4"];

export function IssueDetail() {
  const { user } = useAuth();
  const { id } = useParams<{ id: string }>();
  const [issue, setIssue] = useState<Issue | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [actionError, setActionError] = useState<string | null>(null);
  const [isActing, setIsActing] = useState(false);
  const [resolutionNotes, setResolutionNotes] = useState("");
  const [resolutionImage, setResolutionImage] = useState<File | null>(null);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [overrideForm, setOverrideForm] = useState({ category: "", severity: "", priority: "", departmentId: "" });

  const loadIssue = () => {
    if (!id) return;
    setIsLoading(true);
    getIssueById(id)
      .then(setIssue)
      .catch((err) => setError(err?.response?.data?.error?.message ?? "Failed to load this issue."))
      .finally(() => setIsLoading(false));
  };

  useEffect(loadIssue, [id]);

  useEffect(() => {
    if (user?.role === "ADMIN") {
      listDepartments().then(setDepartments).catch(() => setDepartments([]));
    }
  }, [user]);

  useEffect(() => {
    if (!issue) return;
    const matchedDept = departments.find((d) => d.name === issue.department_name);
    setOverrideForm({
      category: issue.category,
      severity: issue.severity ?? "",
      priority: issue.priority ?? "",
      departmentId: matchedDept?.id ?? "",
    });
  }, [issue, departments]);

  const runAction = async (action: () => Promise<Issue>) => {
    setIsActing(true);
    setActionError(null);
    try {
      const updated = await action();
      setIssue(updated);
    } catch (err: any) {
      setActionError(err?.response?.data?.error?.message ?? "Action failed. Please try again.");
    } finally {
      setIsActing(false);
    }
  };

  const handleOverride = () => {
    if (!issue) return;
    const payload: Record<string, string> = {};
    if (overrideForm.category) payload.category = overrideForm.category;
    if (overrideForm.severity) payload.severity = overrideForm.severity;
    if (overrideForm.priority) payload.priority = overrideForm.priority;
    if (overrideForm.departmentId) payload.department_id = overrideForm.departmentId;
    runAction(() => overrideIssue(issue.id, payload));
  };

  const handleResolve = () => {
    if (!id || !resolutionImage || resolutionNotes.trim().length < 5) {
      setActionError("Add resolution notes (5+ characters) and a photo before submitting.");
      return;
    }
    runAction(() => resolveIssue(id, resolutionNotes, resolutionImage));
  };

  if (isLoading) {
    return <div className="mx-auto max-w-2xl px-4 py-10 text-gray-500">Loading...</div>;
  }

  if (error || !issue) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-10 text-red-600" role="alert">
        {error ?? "Issue not found."}
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <p className="font-mono text-sm text-gray-500">{issue.reference_code}</p>
      <div className="mt-1 flex items-center justify-between gap-4">
        <h1 className="text-2xl font-bold text-gray-900">{issue.title}</h1>
        <div className="flex flex-shrink-0 gap-1.5">
          <SLABadge status={issue.sla_status} />
          <StatusBadge status={issue.status} />
        </div>
      </div>

      <img src={issue.image_url} alt={issue.title} className="mt-4 w-full rounded-lg object-cover" style={{ maxHeight: 360 }} />

      <div className="mt-6 rounded-lg border border-gray-200 bg-white p-4">
        <StatusTimeline status={issue.status} />
      </div>

      <dl className="mt-6 grid grid-cols-2 gap-4 text-sm">
        <div>
          <dt className="text-gray-500">Category</dt>
          <dd className="font-medium text-gray-900">{issue.category.replaceAll("_", " ")}</dd>
        </div>
        <div>
          <dt className="text-gray-500">Severity</dt>
          <dd className="font-medium text-gray-900">{issue.severity ?? "Pending review"}</dd>
        </div>
        <div>
          <dt className="text-gray-500">Department</dt>
          <dd className="font-medium text-gray-900">{issue.department_name ?? "Not yet assigned"}</dd>
        </div>
        <div>
          <dt className="text-gray-500">Priority</dt>
          <dd className="font-medium text-gray-900">{issue.priority ?? "Pending review"}</dd>
        </div>
        {issue.sla_status !== "NOT_APPLICABLE" && (
          <div>
            <dt className="text-gray-500">SLA</dt>
            <dd className="font-medium text-gray-900">
              {issue.sla_status === "BREACHED"
                ? `Breached by ${Math.abs(issue.remaining_hours ?? 0).toFixed(1)}h`
                : `${(issue.remaining_hours ?? 0).toFixed(1)}h remaining of ${issue.sla_hours}h`}
            </dd>
          </div>
        )}
        <div>
          <dt className="text-gray-500">Reported on</dt>
          <dd className="font-medium text-gray-900">{new Date(issue.created_at).toLocaleString()}</dd>
        </div>
        <div>
          <dt className="text-gray-500">Location</dt>
          <dd className="font-medium text-gray-900">
            {issue.address || `${issue.latitude.toFixed(5)}, ${issue.longitude.toFixed(5)}`}
          </dd>
        </div>
      </dl>

      <div className="mt-6">
        <h2 className="text-sm font-medium text-gray-500">Description</h2>
        <p className="mt-1 text-gray-900">{issue.description}</p>
      </div>

      {issue.report_count > 1 && (
        <p className="mt-4 text-sm text-gray-500">
          Reported by {issue.report_count} citizens — this has increased its priority.
        </p>
      )}

      {issue.ai_summary && (
        <div className="mt-6 rounded-lg bg-blue-50 p-4">
          <h2 className="text-sm font-medium text-blue-800">AI Summary</h2>
          <p className="mt-1 text-sm text-blue-900">{issue.ai_summary}</p>
        </div>
      )}

      {issue.resolution_notes && (
        <div className="mt-6 rounded-lg bg-green-50 p-4">
          <h2 className="text-sm font-medium text-green-800">Resolution</h2>
          <p className="mt-1 text-sm text-green-900">{issue.resolution_notes}</p>
          {issue.resolution_image_url && (
            <img
              src={issue.resolution_image_url}
              alt="Resolution evidence"
              className="mt-2 w-full rounded-md object-cover"
              style={{ maxHeight: 240 }}
            />
          )}
        </div>
      )}

      {actionError && (
        <p role="alert" className="mt-4 text-sm text-red-600">
          {actionError}
        </p>
      )}

      {user?.role === "ADMIN" && (
        <div className="mt-6 rounded-lg border border-violet-300 bg-violet-50 p-4">
          <h2 className="text-sm font-semibold text-violet-900">Admin Override</h2>
          <p className="mt-1 text-xs text-violet-700">
            Overrides the AI's classification and/or reassigns the department. Recorded in the audit log.
          </p>
          <div className="mt-3 grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600">Category</label>
              <select
                value={overrideForm.category}
                onChange={(e) => setOverrideForm((f) => ({ ...f, category: e.target.value }))}
                className="mt-1 w-full rounded-md border border-gray-300 px-2 py-1.5 text-sm"
              >
                {ISSUE_CATEGORIES.map((c) => (
                  <option key={c.value} value={c.value}>
                    {c.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600">Severity</label>
              <select
                value={overrideForm.severity}
                onChange={(e) => setOverrideForm((f) => ({ ...f, severity: e.target.value }))}
                className="mt-1 w-full rounded-md border border-gray-300 px-2 py-1.5 text-sm"
              >
                <option value="">— none —</option>
                {SEVERITIES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600">Priority</label>
              <select
                value={overrideForm.priority}
                onChange={(e) => setOverrideForm((f) => ({ ...f, priority: e.target.value }))}
                className="mt-1 w-full rounded-md border border-gray-300 px-2 py-1.5 text-sm"
              >
                <option value="">— none —</option>
                {PRIORITIES.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600">Department</label>
              <select
                value={overrideForm.departmentId}
                onChange={(e) => setOverrideForm((f) => ({ ...f, departmentId: e.target.value }))}
                className="mt-1 w-full rounded-md border border-gray-300 px-2 py-1.5 text-sm"
              >
                <option value="">— unassigned —</option>
                {departments.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name}
                  </option>
                ))}
              </select>
            </div>
          </div>
          <button
            onClick={handleOverride}
            disabled={isActing}
            className="mt-3 w-full rounded-md bg-violet-600 px-4 py-2 text-sm font-semibold text-white hover:bg-violet-700 disabled:opacity-50"
          >
            Apply Override
          </button>
        </div>
      )}

      {issue.can_manage && issue.status === "ASSIGNED" && (
        <button
          onClick={() => runAction(() => updateIssueStatus(issue.id, "ACKNOWLEDGED"))}
          disabled={isActing}
          className="mt-4 w-full rounded-md bg-civic-600 px-4 py-2 font-semibold text-white hover:bg-civic-700 disabled:opacity-50"
        >
          Acknowledge
        </button>
      )}

      {issue.can_manage && (issue.status === "ACKNOWLEDGED" || issue.status === "REOPENED") && (
        <button
          onClick={() => runAction(() => updateIssueStatus(issue.id, "IN_PROGRESS"))}
          disabled={isActing}
          className="mt-4 w-full rounded-md bg-civic-600 px-4 py-2 font-semibold text-white hover:bg-civic-700 disabled:opacity-50"
        >
          {issue.status === "REOPENED" ? "Resume Progress" : "Start Progress"}
        </button>
      )}

      {issue.can_manage && issue.status === "IN_PROGRESS" && (
        <div className="mt-6 rounded-lg border border-gray-200 bg-white p-4">
          <h2 className="text-sm font-semibold text-gray-900">Mark as Resolved</h2>
          <textarea
            rows={3}
            value={resolutionNotes}
            onChange={(e) => setResolutionNotes(e.target.value)}
            placeholder="Describe the work done to resolve this issue."
            className="mt-2 w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-civic-500 focus:outline-none focus:ring-1 focus:ring-civic-500"
          />
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={(e) => setResolutionImage(e.target.files?.[0] ?? null)}
            className="mt-2 w-full text-sm"
          />
          <button
            onClick={handleResolve}
            disabled={isActing}
            className="mt-3 w-full rounded-md bg-civic-600 px-4 py-2 font-semibold text-white hover:bg-civic-700 disabled:opacity-50"
          >
            {isActing ? "Submitting..." : "Submit Resolution"}
          </button>
        </div>
      )}

      {issue.is_own_report && issue.status === "RESOLVED" && (
        <div className="mt-6 rounded-lg border border-amber-300 bg-amber-50 p-4">
          <p className="font-medium text-amber-900">
            This issue has been marked as resolved. Was the issue actually fixed?
          </p>
          <div className="mt-3 flex gap-3">
            <button
              onClick={() => runAction(() => verifyIssue(issue.id, true))}
              disabled={isActing}
              className="flex-1 rounded-md bg-civic-600 px-3 py-2 text-sm font-medium text-white hover:bg-civic-700 disabled:opacity-50"
            >
              Yes, resolved
            </button>
            <button
              onClick={() => runAction(() => verifyIssue(issue.id, false))}
              disabled={isActing}
              className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
            >
              No, still unresolved
            </button>
          </div>
        </div>
      )}

      {issue.status_history.length > 0 && (
        <div className="mt-8">
          <h2 className="text-sm font-medium text-gray-500">Activity Log</h2>
          <ul className="mt-2 space-y-2">
            {issue.status_history.map((entry, index) => (
              <li key={index} className="text-xs text-gray-500">
                <span className="font-medium text-gray-700">{entry.new_status.replaceAll("_", " ")}</span>
                {" — "}
                {new Date(entry.timestamp).toLocaleString()}
                {entry.comment && <span className="block text-gray-400">{entry.comment}</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
