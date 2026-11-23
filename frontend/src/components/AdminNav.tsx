import { Link, useLocation } from "react-router-dom";

const LINKS = [
  { to: "/admin", label: "Dashboard" },
  { to: "/admin/issues", label: "Issues" },
  { to: "/admin/departments", label: "Departments" },
  { to: "/admin/users", label: "Users" },
  { to: "/admin/analytics", label: "Audit Log" },
];

export function AdminNav() {
  const location = useLocation();

  return (
    <nav className="flex gap-1 border-b border-gray-200 pb-2 text-sm">
      {LINKS.map((link) => (
        <Link
          key={link.to}
          to={link.to}
          className={`rounded-md px-3 py-1.5 font-medium ${
            location.pathname === link.to ? "bg-civic-100 text-civic-700" : "text-gray-600 hover:bg-gray-100"
          }`}
        >
          {link.label}
        </Link>
      ))}
    </nav>
  );
}
