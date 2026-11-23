export interface CategoryCount {
  category: string;
  count: number;
}

export interface SeverityCount {
  severity: string;
  count: number;
}

export interface DepartmentCount {
  department_name: string;
  count: number;
}

export interface DateCount {
  date: string;
  count: number;
}

export interface ResolutionBucket {
  bucket: string;
  count: number;
}

export interface LongestUnresolvedItem {
  reference_code: string;
  title: string;
  category: string;
  created_at: string;
  days_open: number;
}

export interface DashboardStatistics {
  total_issues: number;
  resolved_issues: number;
  pending_issues: number;
  resolution_rate: number;
  average_resolution_time_days: number | null;
  issues_by_category: CategoryCount[];
  issues_by_severity: SeverityCount[];
  issues_by_department: DepartmentCount[];
  issues_over_time: DateCount[];
  resolution_time_distribution: ResolutionBucket[];
  open_vs_resolved: { open: number; resolved: number };
  longest_unresolved: LongestUnresolvedItem[];
}

export interface MapIssueItem {
  id: string;
  reference_code: string;
  category: string;
  status: string;
  latitude: number;
  longitude: number;
}
