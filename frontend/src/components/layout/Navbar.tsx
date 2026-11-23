import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";
import { listNotifications } from "../../services/notificationService";

export function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    if (!user) {
      setUnreadCount(0);
      return;
    }
    listNotifications(1, 1)
      .then((data) => setUnreadCount(data.unread_count))
      .catch(() => setUnreadCount(0));
  }, [user]);

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <header className="border-b border-gray-200 bg-white">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link to="/" className="text-lg font-bold text-civic-700">
          CivicLens
        </Link>
        <div className="flex items-center gap-4 text-sm">
          <Link to="/public-dashboard" className="text-gray-600 hover:text-civic-700">
            Public Dashboard
          </Link>
          {user ? (
            <>
              <Link
                to={user.role === "CITIZEN" ? "/issues" : "/department/issues"}
                className="text-gray-600 hover:text-civic-700"
              >
                {user.role === "CITIZEN" ? "My Reports" : user.role === "ADMIN" ? "All Issues" : "Department Queue"}
              </Link>
              <Link to="/dashboard" className="text-gray-600 hover:text-civic-700">
                Dashboard
              </Link>
              {user.role === "ADMIN" && (
                <Link to="/admin" className="text-gray-600 hover:text-civic-700">
                  Admin
                </Link>
              )}
              <Link to="/notifications" className="relative text-gray-600 hover:text-civic-700">
                Notifications
                {unreadCount > 0 && (
                  <span className="absolute -right-3 -top-2 flex h-4 w-4 items-center justify-center rounded-full bg-red-600 text-[10px] font-bold text-white">
                    {unreadCount > 9 ? "9+" : unreadCount}
                  </span>
                )}
              </Link>
              <button
                onClick={handleLogout}
                className="rounded-md border border-gray-300 px-3 py-1.5 text-gray-700 hover:bg-gray-50"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-gray-600 hover:text-civic-700">
                Login
              </Link>
              <Link
                to="/register"
                className="rounded-md bg-civic-600 px-3 py-1.5 text-white hover:bg-civic-700"
              >
                Register
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}
