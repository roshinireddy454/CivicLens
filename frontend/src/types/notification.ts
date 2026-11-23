export type NotificationType = "REPORT_CREATED" | "ASSIGNED" | "STATUS_CHANGED" | "RESOLVED" | "REOPENED";

export interface NotificationItem {
  id: string;
  issue_id: string | null;
  type: NotificationType;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface PaginatedNotifications {
  items: NotificationItem[];
  total: number;
  unread_count: number;
  page: number;
  page_size: number;
}
