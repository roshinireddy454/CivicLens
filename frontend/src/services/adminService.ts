import { api } from "./api";
import type {
  AdminSummary,
  AdminUser,
  AdminUserCreatePayload,
  AuditLogItem,
  Department,
  DepartmentCreatePayload,
  IssueOverridePayload,
  PaginatedAuditLog,
} from "../types/admin";
import type { Issue } from "../types/issue";

export async function fetchAdminSummary(): Promise<AdminSummary> {
  const { data } = await api.get<AdminSummary>("/api/admin/summary");
  return data;
}

export async function overrideIssue(id: string, payload: IssueOverridePayload): Promise<Issue> {
  const { data } = await api.patch<Issue>(`/api/admin/issues/${id}/override`, payload);
  return data;
}

export async function listUsers(): Promise<AdminUser[]> {
  const { data } = await api.get<AdminUser[]>("/api/admin/users");
  return data;
}

export async function createUser(payload: AdminUserCreatePayload): Promise<AdminUser> {
  const { data } = await api.post<AdminUser>("/api/admin/users", payload);
  return data;
}

export async function updateUser(id: string, payload: { role?: string; department_id?: string }): Promise<AdminUser> {
  const { data } = await api.patch<AdminUser>(`/api/admin/users/${id}`, payload);
  return data;
}

export async function listAuditLog(page = 1, pageSize = 20): Promise<PaginatedAuditLog> {
  const { data } = await api.get<PaginatedAuditLog>("/api/admin/audit-log", {
    params: { page, page_size: pageSize },
  });
  return data;
}

export async function listDepartments(): Promise<Department[]> {
  const { data } = await api.get<Department[]>("/api/departments");
  return data;
}

export async function createDepartment(payload: DepartmentCreatePayload): Promise<Department> {
  const { data } = await api.post<Department>("/api/departments", payload);
  return data;
}

export async function updateDepartment(id: string, payload: Partial<DepartmentCreatePayload>): Promise<Department> {
  const { data } = await api.patch<Department>(`/api/departments/${id}`, payload);
  return data;
}
