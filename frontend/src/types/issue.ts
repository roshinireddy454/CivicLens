export type IssueCategory =
  | "POTHOLE"
  | "ROAD_DAMAGE"
  | "BROKEN_STREETLIGHT"
  | "GARBAGE"
  | "OVERFLOWING_BIN"
  | "WATER_LEAK"
  | "BLOCKED_DRAIN"
  | "DAMAGED_PUBLIC_INFRASTRUCTURE"
  | "OTHER";

export type IssueSeverity = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type IssuePriority = "P1" | "P2" | "P3" | "P4";
export type IssueStatus =
  | "REPORTED"
  | "AI_TRIAGED"
  | "NEEDS_REVIEW"
  | "ASSIGNED"
  | "ACKNOWLEDGED"
  | "IN_PROGRESS"
  | "RESOLVED"
  | "VERIFIED"
  | "CLOSED"
  | "REOPENED";

export type SLAStatus = "NOT_APPLICABLE" | "ON_TIME" | "AT_RISK" | "BREACHED";

export interface StatusHistoryItem {
  old_status: IssueStatus | null;
  new_status: IssueStatus;
  comment: string | null;
  timestamp: string;
}

export interface Issue {
  id: string;
  reference_code: string;
  title: string;
  description: string;
  category: IssueCategory;
  severity: IssueSeverity | null;
  priority: IssuePriority | null;
  status: IssueStatus;
  latitude: number;
  longitude: number;
  address: string | null;
  image_url: string;
  ai_summary: string | null;
  department_name: string | null;
  report_count: number;
  resolution_notes: string | null;
  resolution_image_url: string | null;
  status_history: StatusHistoryItem[];
  is_own_report: boolean;
  can_manage: boolean;
  sla_status: SLAStatus;
  sla_hours: number | null;
  elapsed_hours: number | null;
  remaining_hours: number | null;
  sla_deadline: string | null;
  created_at: string;
}

export interface DuplicateWarning {
  duplicate_issue_id: string;
  reference_code: string;
  title: string;
  image_url: string;
  similarity_score: number;
  message: string;
}

export interface IssueListItem {
  id: string;
  reference_code: string;
  title: string;
  category: IssueCategory;
  severity: IssueSeverity | null;
  status: IssueStatus;
  image_url: string;
  sla_status: SLAStatus;
  created_at: string;
}

export interface PaginatedIssues {
  items: IssueListItem[];
  total: number;
  page: number;
  page_size: number;
}

export const ISSUE_CATEGORIES: { value: IssueCategory; label: string }[] = [
  { value: "POTHOLE", label: "Pothole" },
  { value: "ROAD_DAMAGE", label: "Road Damage" },
  { value: "BROKEN_STREETLIGHT", label: "Broken Streetlight" },
  { value: "GARBAGE", label: "Garbage" },
  { value: "OVERFLOWING_BIN", label: "Overflowing Bin" },
  { value: "WATER_LEAK", label: "Water Leak" },
  { value: "BLOCKED_DRAIN", label: "Blocked Drain" },
  { value: "DAMAGED_PUBLIC_INFRASTRUCTURE", label: "Damaged Public Infrastructure" },
  { value: "OTHER", label: "Other" },
];
