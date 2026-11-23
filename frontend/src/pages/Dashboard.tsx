import { useAuth } from "../context/AuthContext";

export function Dashboard() {
  const { user } = useAuth();

  return (
    <div className="mx-auto max-w-4xl px-4 py-12">
      <h1 className="text-2xl font-bold text-gray-900">Welcome, {user?.name}</h1>
      <p className="mt-2 text-gray-600">
        Role: <span className="font-medium">{user?.role}</span>
      </p>
      <p className="mt-6 text-gray-500">
        Issue reporting, tracking, and analytics widgets will be added in the next phases.
      </p>
    </div>
  );
}
