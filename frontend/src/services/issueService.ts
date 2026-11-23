import { api } from "./api";
import type { Issue, IssueCategory, IssuePriority, IssueSeverity, IssueStatus, PaginatedIssues } from "../types/issue";

export interface IssueListFilters {
  category?: IssueCategory;
  severity?: IssueSeverity;
  status?: IssueStatus;
  priority?: IssuePriority;
  sla_status?: string;
  search?: string;
}

export interface CreateIssuePayload {
  title: string;
  description: string;
  category: IssueCategory;
  latitude: number;
  longitude: number;
  address?: string | null;
  image: File;
  duplicateOf?: string;
}

export async function createIssue(payload: CreateIssuePayload): Promise<Issue> {
  const formData = new FormData();
  formData.append("title", payload.title);
  formData.append("description", payload.description);
  formData.append("category", payload.category);
  formData.append("latitude", String(payload.latitude));
  formData.append("longitude", String(payload.longitude));
  if (payload.address) {
    formData.append("address", payload.address);
  }
  if (payload.duplicateOf) {
    formData.append("duplicate_of", payload.duplicateOf);
  }
  formData.append("image", payload.image);

  const { data } = await api.post<Issue>("/api/issues", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function listMyIssues(
  page = 1,
  pageSize = 10,
  filters: IssueListFilters = {}
): Promise<PaginatedIssues> {
  const { data } = await api.get<PaginatedIssues>("/api/issues", {
    params: { page, page_size: pageSize, ...filters },
  });
  return data;
}

export async function getIssueById(id: string): Promise<Issue> {
  const { data } = await api.get<Issue>(`/api/issues/${id}`);
  return data;
}

export async function updateIssueStatus(id: string, newStatus: IssueStatus, comment?: string): Promise<Issue> {
  const { data } = await api.post<Issue>(`/api/issues/${id}/status`, { new_status: newStatus, comment });
  return data;
}

export async function resolveIssue(id: string, resolutionNotes: string, image: File): Promise<Issue> {
  const formData = new FormData();
  formData.append("resolution_notes", resolutionNotes);
  formData.append("resolution_image", image);

  const { data } = await api.post<Issue>(`/api/issues/${id}/resolve`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function verifyIssue(id: string, verified: boolean): Promise<Issue> {
  const { data } = await api.post<Issue>(`/api/issues/${id}/verify`, { verified });
  return data;
}
