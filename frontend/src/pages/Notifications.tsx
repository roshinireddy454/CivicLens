import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { listNotifications, markNotificationRead } from "../services/notificationService";
import type { NotificationItem } from "../types/notification";

export function Notifications() {
  const navigate = useNavigate();
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listNotifications()
      .then((data) => setItems(data.items))
      .catch(() => setError("Failed to load notifications."))
      .finally(() => setIsLoading(false));
  }, []);

  const handleClick = async (notification: NotificationItem) => {
    if (!notification.is_read) {
      try {
        await markNotificationRead(notification.id);
        setItems((prev) => prev.map((n) => (n.id === notification.id ? { ...n, is_read: true } : n)));
      } catch {
        // Non-critical — navigation still proceeds even if marking read fails.
      }
    }
    if (notification.issue_id) {
      navigate(`/issues/${notification.issue_id}`);
    }
  };

  return (
    <div className="mx-auto max-w-2xl px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900">Notifications</h1>

      {isLoading && <p className="mt-6 text-gray-500">Loading...</p>}
      {error && (
        <p role="alert" className="mt-6 text-red-600">
          {error}
        </p>
      )}
      {!isLoading && items.length === 0 && <p className="mt-6 text-gray-500">You have no notifications yet.</p>}

      <ul className="mt-6 space-y-2">
        {items.map((notification) => (
          <li key={notification.id}>
            <button
              onClick={() => handleClick(notification)}
              className={`w-full rounded-lg border p-4 text-left transition hover:border-civic-300 ${
                notification.is_read ? "border-gray-200 bg-white" : "border-civic-200 bg-civic-50"
              }`}
            >
              <p className={`text-sm ${notification.is_read ? "text-gray-700" : "font-medium text-gray-900"}`}>
                {notification.message}
              </p>
              <p className="mt-1 text-xs text-gray-500">{new Date(notification.created_at).toLocaleString()}</p>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
