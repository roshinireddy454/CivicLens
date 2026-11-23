import { useEffect, useState } from "react";

import { AdminNav } from "../components/AdminNav";
import { createUser, listDepartments, listUsers } from "../services/adminService";
import type { AdminRole, AdminUser, Department } from "../types/admin";

const EMPTY_FORM = { name: "", email: "", password: "", role: "DEPARTMENT_OFFICER" as AdminRole, department_id: "" };

export function AdminUsers() {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [isSaving, setIsSaving] = useState(false);

  const load = () => {
    setIsLoading(true);
    Promise.all([listUsers(), listDepartments()])
      .then(([userData, deptData]) => {
        setUsers(userData);
        setDepartments(deptData);
      })
      .catch(() => setError("Failed to load users."))
      .finally(() => setIsLoading(false));
  };

  useEffect(load, []);

  const handleSubmit = async () => {
    setError(null);
    setIsSaving(true);
    try {
      await createUser({
        name: form.name,
        email: form.email,
        password: form.password,
        role: form.role,
        department_id: form.department_id || undefined,
      });
      setForm(EMPTY_FORM);
      load();
    } catch (err: any) {
      setError(err?.response?.data?.error?.message ?? "Failed to create user.");
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900">Users</h1>
      <div className="mt-4">
        <AdminNav />
      </div>

      <div className="mt-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="text-sm font-semibold text-gray-900">Create Officer or Admin Account</h2>
        <p className="mt-1 text-xs text-gray-500">Citizens self-register; use this only for staff accounts.</p>
        <div className="mt-3 grid grid-cols-2 gap-3">
          <input
            type="text"
            placeholder="Full name"
            value={form.name}
            onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm"
          />
          <input
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm"
          />
          <input
            type="password"
            placeholder="Temporary password"
            value={form.password}
            onChange={(e) => setForm((f) => ({ ...f, password: e.target.value }))}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm"
          />
          <select
            value={form.role}
            onChange={(e) => setForm((f) => ({ ...f, role: e.target.value as AdminRole }))}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm"
          >
            <option value="DEPARTMENT_OFFICER">Department Officer</option>
            <option value="ADMIN">Admin</option>
          </select>
          {form.role === "DEPARTMENT_OFFICER" && (
            <select
              value={form.department_id}
              onChange={(e) => setForm((f) => ({ ...f, department_id: e.target.value }))}
              className="col-span-2 rounded-md border border-gray-300 px-3 py-1.5 text-sm"
            >
              <option value="">Select department</option>
              {departments.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
          )}
        </div>
        {error && (
          <p role="alert" className="mt-2 text-sm text-red-600">
            {error}
          </p>
        )}
        <button
          onClick={handleSubmit}
          disabled={isSaving || !form.name || !form.email || form.password.length < 8}
          className="mt-3 rounded-md bg-civic-600 px-4 py-2 text-sm font-semibold text-white hover:bg-civic-700 disabled:opacity-50"
        >
          {isSaving ? "Creating..." : "Create Account"}
        </button>
      </div>

      {isLoading && <p className="mt-6 text-gray-500">Loading...</p>}

      <div className="mt-6 space-y-2">
        {users.map((u) => (
          <div key={u.id} className="flex items-center justify-between rounded-lg border border-gray-200 bg-white p-4">
            <div>
              <p className="text-sm font-semibold text-gray-900">{u.name}</p>
              <p className="text-xs text-gray-500">{u.email}</p>
            </div>
            <span className="rounded-full bg-gray-100 px-2.5 py-0.5 text-xs font-medium text-gray-700">{u.role}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
