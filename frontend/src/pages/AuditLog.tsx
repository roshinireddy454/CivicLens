import { useEffect, useState } from "react";

import { AdminNav } from "../components/AdminNav";
import { listAuditLog } from "../services/adminService";
import type { AuditLogItem } from "../types/admin";

function formatValue(raw: string | null): string {
  if (!raw) return "—";
  try {
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === "object" && "field" in parsed && "value" in parsed) {
      return `${parsed.field}: ${parsed.value ?? "—"}`;
    }
    return JSON.stringify(parsed);
  } catch {
    return raw;
  }
}

export function AuditLog() {
  const [items, setItems] = useState<AuditLogItem[]>([]);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setIsLoading(true);
    listAuditLog(page)
      .then((data) => {
        setItems(data.items);
        setTotal(data.total);
      })
      .catch(() => setError("Failed to load audit log."))
      .finally(() => setIsLoading(false));
  }, [page]);

  const totalPages = Math.max(1, Math.ceil(total / 20));

  return (
    <div className="mx-auto max-w-4xl px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900">Audit Log</h1>
      <div className="mt-4">
        <AdminNav />
      </div>

      {isLoading && <p className="mt-6 text-gray-500">Loading...</p>}
      {error && (
        <p role="alert" className="mt-6 text-red-600">
          {error}
        </p>
      )}
      {!isLoading && items.length === 0 && <p className="mt-6 text-gray-500">No administrative actions recorded yet.</p>}

      <div className="mt-6 overflow-x-auto rounded-lg border border-gray-200 bg-white">
        <table className="w-full text-left text-sm">
          <thead className="bg-gray-50 text-xs uppercase text-gray-500">
            <tr>
              <th className="px-4 py-2">When</th>
              <th className="px-4 py-2">Admin</th>
              <th className="px-4 py-2">Action</th>
              <th className="px-4 py-2">Entity</th>
              <th className="px-4 py-2">Previous</th>
              <th className="px-4 py-2">New</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {items.map((entry) => (
              <tr key={entry.id}>
                <td className="px-4 py-2 text-xs text-gray-500">{new Date(entry.created_at).toLocaleString()}</td>
                <td className="px-4 py-2 text-xs text-gray-700">{entry.admin_name}</td>
                <td className="px-4 py-2 text-xs font-medium text-gray-900">{entry.action.replaceAll("_", " ")}</td>
                <td className="px-4 py-2 font-mono text-xs text-gray-500">{entry.entity_type}</td>
                <td className="px-4 py-2 text-xs text-gray-500">{formatValue(entry.previous_value)}</td>
                <td className="px-4 py-2 text-xs text-gray-500">{formatValue(entry.new_value)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {total > 20 && (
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
