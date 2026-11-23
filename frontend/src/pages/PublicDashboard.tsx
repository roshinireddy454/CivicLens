import "leaflet/dist/leaflet.css";

import { useEffect, useState, type ReactNode } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";

import { DashboardCard } from "../components/DashboardCard";
import {
  AXIS,
  CATEGORICAL_COLORS,
  GRIDLINE,
  MUTED_INK,
  SEQUENTIAL_BLUE,
  SEVERITY_COLORS,
  STATUS_COLORS,
  categoryColor,
  mapMarkerColor,
} from "../lib/chartTheme";
import { fetchDashboardStatistics, fetchMapIssues } from "../services/dashboardService";
import type { DashboardStatistics, MapIssueItem } from "../types/dashboard";

const CHART_MARGIN = { top: 8, right: 8, left: 0, bottom: 0 };

function ChartCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4">
      <h2 className="text-sm font-semibold text-gray-700">{title}</h2>
      <div className="mt-3" style={{ height: 220 }}>
        {children}
      </div>
    </div>
  );
}

export function PublicDashboard() {
  const [stats, setStats] = useState<DashboardStatistics | null>(null);
  const [mapIssues, setMapIssues] = useState<MapIssueItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([fetchDashboardStatistics(), fetchMapIssues()])
      .then(([statsData, mapData]) => {
        setStats(statsData);
        setMapIssues(mapData);
      })
      .catch(() => setError("Failed to load dashboard data."))
      .finally(() => setIsLoading(false));
  }, []);

  if (isLoading) {
    return <div className="mx-auto max-w-6xl px-4 py-10 text-gray-500">Loading dashboard...</div>;
  }

  if (error || !stats) {
    return (
      <div className="mx-auto max-w-6xl px-4 py-10 text-red-600" role="alert">
        {error ?? "Dashboard data unavailable."}
      </div>
    );
  }

  const mapCenter: [number, number] =
    mapIssues.length > 0
      ? [
          mapIssues.reduce((sum, i) => sum + i.latitude, 0) / mapIssues.length,
          mapIssues.reduce((sum, i) => sum + i.longitude, 0) / mapIssues.length,
        ]
      : [20, 0];

  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <h1 className="text-2xl font-bold text-gray-900">Public Transparency Dashboard</h1>
      <p className="mt-1 text-sm text-gray-500">
        Anonymized, real-time civic issue statistics computed directly from reported data.
      </p>

      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-5">
        <DashboardCard label="Total Issues" value={stats.total_issues} />
        <DashboardCard label="Resolved" value={stats.resolved_issues} />
        <DashboardCard label="Pending" value={stats.pending_issues} />
        <DashboardCard label="Resolution Rate" value={`${stats.resolution_rate}%`} />
        <DashboardCard
          label="Avg. Resolution Time"
          value={stats.average_resolution_time_days !== null ? `${stats.average_resolution_time_days}d` : "—"}
        />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <ChartCard title="Issues by Category">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={stats.issues_by_category} margin={CHART_MARGIN}>
              <CartesianGrid stroke={GRIDLINE} vertical={false} />
              <XAxis
                dataKey="category"
                tick={{ fill: MUTED_INK, fontSize: 11 }}
                tickFormatter={(v: string) => v.replaceAll("_", " ")}
                interval={0}
                angle={-25}
                textAnchor="end"
                height={50}
              />
              <YAxis tick={{ fill: MUTED_INK, fontSize: 11 }} allowDecimals={false} />
              <Tooltip formatter={(value: number) => [value, "Issues"]} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {stats.issues_by_category.map((entry, index) => (
                  <Cell key={entry.category} fill={categoryColor(entry.category, index)} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Issues by Severity">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={stats.issues_by_severity} margin={CHART_MARGIN}>
              <CartesianGrid stroke={GRIDLINE} vertical={false} />
              <XAxis dataKey="severity" tick={{ fill: MUTED_INK, fontSize: 11 }} />
              <YAxis tick={{ fill: MUTED_INK, fontSize: 11 }} allowDecimals={false} />
              <Tooltip formatter={(value: number) => [value, "Issues"]} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {stats.issues_by_severity.map((entry) => (
                  <Cell key={entry.severity} fill={SEVERITY_COLORS[entry.severity] ?? MUTED_INK} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Issues by Department">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={stats.issues_by_department} layout="vertical" margin={CHART_MARGIN}>
              <CartesianGrid stroke={GRIDLINE} horizontal={false} />
              <XAxis type="number" tick={{ fill: MUTED_INK, fontSize: 11 }} allowDecimals={false} />
              <YAxis
                type="category"
                dataKey="department_name"
                tick={{ fill: MUTED_INK, fontSize: 11 }}
                width={110}
              />
              <Tooltip formatter={(value: number) => [value, "Issues"]} />
              <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                {stats.issues_by_department.map((entry, index) => (
                  <Cell key={entry.department_name} fill={CATEGORICAL_COLORS[index % CATEGORICAL_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Issues Over Time">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={stats.issues_over_time} margin={CHART_MARGIN}>
              <CartesianGrid stroke={GRIDLINE} vertical={false} />
              <XAxis dataKey="date" tick={{ fill: MUTED_INK, fontSize: 11 }} />
              <YAxis tick={{ fill: MUTED_INK, fontSize: 11 }} allowDecimals={false} />
              <Tooltip formatter={(value: number) => [value, "Issues"]} />
              <Line
                type="monotone"
                dataKey="count"
                stroke={CATEGORICAL_COLORS[0]}
                strokeWidth={2}
                dot={{ r: 3, fill: CATEGORICAL_COLORS[0] }}
              />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Resolution Time Distribution">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={stats.resolution_time_distribution} margin={CHART_MARGIN}>
              <CartesianGrid stroke={GRIDLINE} vertical={false} />
              <XAxis dataKey="bucket" tick={{ fill: MUTED_INK, fontSize: 11 }} />
              <YAxis tick={{ fill: MUTED_INK, fontSize: 11 }} allowDecimals={false} />
              <Tooltip formatter={(value: number) => [value, "Issues"]} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {stats.resolution_time_distribution.map((entry, index) => (
                  <Cell key={entry.bucket} fill={SEQUENTIAL_BLUE[index % SEQUENTIAL_BLUE.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Open vs Resolved">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart margin={CHART_MARGIN}>
              <Tooltip formatter={(value: number) => [value, "Issues"]} />
              <Legend wrapperStyle={{ fontSize: 12, color: MUTED_INK }} />
              <Pie
                data={[
                  { name: "Open", value: stats.open_vs_resolved.open },
                  { name: "Resolved", value: stats.open_vs_resolved.resolved },
                ]}
                dataKey="value"
                nameKey="name"
                innerRadius={45}
                outerRadius={75}
              >
                <Cell fill={CATEGORICAL_COLORS[0]} />
                <Cell fill={STATUS_COLORS.good} />
              </Pie>
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      <div className="mt-6 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="text-sm font-semibold text-gray-700">Issue Map</h2>
        <p className="mt-1 text-xs text-gray-500">
          Locations are approximate (rounded to ~100m) to protect reporter privacy.
        </p>
        <div className="mt-3 overflow-hidden rounded-md" style={{ height: 360 }}>
          <MapContainer center={mapCenter} zoom={mapIssues.length > 0 ? 13 : 2} style={{ height: "100%", width: "100%" }}>
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {mapIssues.map((issue) => (
              <CircleMarker
                key={issue.id}
                center={[issue.latitude, issue.longitude]}
                radius={7}
                pathOptions={{ color: mapMarkerColor(issue.status), fillColor: mapMarkerColor(issue.status), fillOpacity: 0.8 }}
              >
                <Popup>
                  <p className="font-mono text-xs">{issue.reference_code}</p>
                  <p className="text-sm font-medium">{issue.category.replaceAll("_", " ")}</p>
                  <p className="text-xs text-gray-500">{issue.status.replaceAll("_", " ")}</p>
                </Popup>
              </CircleMarker>
            ))}
          </MapContainer>
        </div>
        <div className="mt-3 flex gap-4 text-xs text-gray-600">
          <span className="flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: CATEGORICAL_COLORS[0] }} /> Reported
          </span>
          <span className="flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: STATUS_COLORS.warning }} /> In Progress
          </span>
          <span className="flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: STATUS_COLORS.good }} /> Resolved
          </span>
        </div>
      </div>

      {stats.longest_unresolved.length > 0 && (
        <div className="mt-6 rounded-lg border border-gray-200 bg-white p-4">
          <h2 className="text-sm font-semibold text-gray-700">Longest Unresolved Issues</h2>
          <ul className="mt-3 divide-y divide-gray-100">
            {stats.longest_unresolved.map((item) => (
              <li key={item.reference_code} className="flex items-center justify-between py-2 text-sm">
                <div>
                  <p className="font-medium text-gray-900">{item.title}</p>
                  <p className="font-mono text-xs text-gray-500">
                    {item.reference_code} &middot; {item.category.replaceAll("_", " ")}
                  </p>
                </div>
                <span className="text-xs font-medium text-amber-700">{item.days_open}d open</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
