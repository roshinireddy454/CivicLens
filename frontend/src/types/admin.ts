import type { IssueCategory, IssuePriority, IssueSeverity } from "./issue";

export interface AdminSummary {
  total_issues: number;
  ai_pending_review: number;
  unassigned_issues: number;
  sla_breaches: number;
  high_priority_issues: number;
}

export interface IssueOverridePayload {
  category?: IssueCategory;
  severity?: IssueSeverity;
  priority?: IssuePriority;
  department_id?: string;
}

export interface AuditLogItem {
  id: string;
  admin_id: string;
  admin_name: string;
  action: string;
  entity_type: string;
  entity_id: string;
  previous_value: string | null;
  new_value: string | null;
  created_at: string;
}

export interface PaginatedAuditLog {
  items: AuditLogItem[];
  total: number;
  page: number;
  page_size: number;
}

export type AdminRole = "CITIZEN" | "DEPARTMENT_OFFICER" | "ADMIN";

export interface AdminUser {
  id: string;
  name: string;
  email: string;
  role: AdminRole;
  department_id: string | null;
  created_at: string;
}

export interface AdminUserCreatePayload {
  name: string;
  email: string;
  password: string;
  role: AdminRole;
  department_id?: string;
}

export interface Department {
  id: string;
  name: string;
  description: string | null;
  category: string;
  contact_email: string | null;
}

export interface DepartmentCreatePayload {
  name: string;
  description?: string;
  category: string;
  contact_email?: string;
}
