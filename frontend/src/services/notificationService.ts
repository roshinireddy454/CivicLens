import { api } from "./api";
import type { NotificationItem, PaginatedNotifications } from "../types/notification";

export async function listNotifications(page = 1, pageSize = 20): Promise<PaginatedNotifications> {
  const { data } = await api.get<PaginatedNotifications>("/api/notifications", {
    params: { page, page_size: pageSize },
  });
  return data;
}

export async function markNotificationRead(id: string): Promise<NotificationItem> {
  const { data } = await api.patch<NotificationItem>(`/api/notifications/${id}/read`);
  return data;
}
