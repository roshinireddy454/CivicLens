import { useEffect, useState } from "react";

import { AdminNav } from "../components/AdminNav";
import { createDepartment, listDepartments, updateDepartment } from "../services/adminService";
import type { Department } from "../types/admin";

const EMPTY_FORM = { name: "", description: "", category: "", contact_email: "" };

export function AdminDepartments() {
  const [departments, setDepartments] = useState<Department[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  const load = () => {
    setIsLoading(true);
    listDepartments()
      .then(setDepartments)
      .catch(() => setError("Failed to load departments."))
      .finally(() => setIsLoading(false));
  };

  useEffect(load, []);

  const startEdit = (dept: Department) => {
    setEditingId(dept.id);
    setForm({
      name: dept.name,
      description: dept.description ?? "",
      category: dept.category,
      contact_email: dept.contact_email ?? "",
    });
  };

  const cancelEdit = () => {
    setEditingId(null);
    setForm(EMPTY_FORM);
  };

  const handleSubmit = async () => {
    setError(null);
    setIsSaving(true);
    try {
      if (editingId) {
        await updateDepartment(editingId, form);
      } else {
        await createDepartment(form);
      }
      cancelEdit();
      load();
    } catch (err: any) {
      setError(err?.response?.data?.error?.message ?? "Failed to save department.");
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900">Departments</h1>
      <div className="mt-4">
        <AdminNav />
      </div>

      <div className="mt-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="text-sm font-semibold text-gray-900">{editingId ? "Edit Department" : "Add Department"}</h2>
        <div className="mt-3 grid grid-cols-2 gap-3">
          <input
            type="text"
            placeholder="Name"
            value={form.name}
            onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm"
          />
          <input
            type="text"
            placeholder="Category code (e.g. ROADS)"
            value={form.category}
            onChange={(e) => setForm((f) => ({ ...f, category: e.target.value }))}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm"
          />
          <input
            type="email"
            placeholder="Contact email"
            value={form.contact_email}
            onChange={(e) => setForm((f) => ({ ...f, contact_email: e.target.value }))}
            className="col-span-2 rounded-md border border-gray-300 px-3 py-1.5 text-sm"
          />
          <textarea
            placeholder="Description"
            value={form.description}
            onChange={(e) => setForm((f) => ({ ...f, description: e.target.value }))}
            className="col-span-2 rounded-md border border-gray-300 px-3 py-1.5 text-sm"
            rows={2}
          />
        </div>
        {error && (
          <p role="alert" className="mt-2 text-sm text-red-600">
            {error}
          </p>
        )}
        <div className="mt-3 flex gap-2">
          <button
            onClick={handleSubmit}
            disabled={isSaving || !form.name || !form.category}
            className="rounded-md bg-civic-600 px-4 py-2 text-sm font-semibold text-white hover:bg-civic-700 disabled:opacity-50"
          >
            {isSaving ? "Saving..." : editingId ? "Save Changes" : "Create Department"}
          </button>
          {editingId && (
            <button onClick={cancelEdit} className="rounded-md border border-gray-300 px-4 py-2 text-sm text-gray-700">
              Cancel
            </button>
          )}
        </div>
      </div>

      {isLoading && <p className="mt-6 text-gray-500">Loading...</p>}

      <div className="mt-6 space-y-2">
        {departments.map((dept) => (
          <div key={dept.id} className="flex items-center justify-between rounded-lg border border-gray-200 bg-white p-4">
            <div>
              <p className="text-sm font-semibold text-gray-900">{dept.name}</p>
              <p className="text-xs text-gray-500">{dept.category}</p>
              {dept.description && <p className="mt-1 text-xs text-gray-500">{dept.description}</p>}
            </div>
            <button
              onClick={() => startEdit(dept)}
              className="rounded-md border border-gray-300 px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50"
            >
              Edit
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
