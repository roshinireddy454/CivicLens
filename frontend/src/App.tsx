import { Route, Routes } from "react-router-dom";

import { AdminRoute } from "./components/layout/AdminRoute";
import { Footer } from "./components/layout/Footer";
import { Navbar } from "./components/layout/Navbar";
import { ProtectedRoute } from "./components/layout/ProtectedRoute";
import { AdminDashboard } from "./pages/AdminDashboard";
import { AdminDepartments } from "./pages/AdminDepartments";
import { AdminUsers } from "./pages/AdminUsers";
import { AuditLog } from "./pages/AuditLog";
import { ComingSoon } from "./pages/ComingSoon";
import { Dashboard } from "./pages/Dashboard";
import { IssueDetail } from "./pages/IssueDetail";
import { IssuesList } from "./pages/IssuesList";
import { Landing } from "./pages/Landing";
import { Login } from "./pages/Login";
import { Notifications } from "./pages/Notifications";
import { PublicDashboard } from "./pages/PublicDashboard";
import { Register } from "./pages/Register";
import { Report } from "./pages/Report";

function App() {
  return (
    <div className="flex min-h-screen flex-col bg-gray-50">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/report"
            element={
              <ProtectedRoute>
                <Report />
              </ProtectedRoute>
            }
          />
          <Route
            path="/issues"
            element={
              <ProtectedRoute>
                <IssuesList />
              </ProtectedRoute>
            }
          />
          <Route
            path="/issues/:id"
            element={
              <ProtectedRoute>
                <IssueDetail />
              </ProtectedRoute>
            }
          />
          <Route path="/map" element={<ComingSoon title="Nearby Issues Map" />} />
          <Route path="/public-dashboard" element={<PublicDashboard />} />
          <Route
            path="/notifications"
            element={
              <ProtectedRoute>
                <Notifications />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin"
            element={
              <AdminRoute>
                <AdminDashboard />
              </AdminRoute>
            }
          />
          <Route
            path="/admin/issues"
            element={
              <AdminRoute>
                <IssuesList />
              </AdminRoute>
            }
          />
          <Route
            path="/admin/departments"
            element={
              <AdminRoute>
                <AdminDepartments />
              </AdminRoute>
            }
          />
          <Route
            path="/admin/users"
            element={
              <AdminRoute>
                <AdminUsers />
              </AdminRoute>
            }
          />
          <Route
            path="/admin/analytics"
            element={
              <AdminRoute>
                <AuditLog />
              </AdminRoute>
            }
          />
          <Route
            path="/department"
            element={
              <ProtectedRoute>
                <IssuesList />
              </ProtectedRoute>
            }
          />
          <Route
            path="/department/issues"
            element={
              <ProtectedRoute>
                <IssuesList />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<ComingSoon title="Page not found" />} />
        </Routes>
      </main>
      <Footer />
    </div>
  );
}

export default App;
