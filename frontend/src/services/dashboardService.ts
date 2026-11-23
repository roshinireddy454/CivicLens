import { api } from "./api";
import type { DashboardStatistics, MapIssueItem } from "../types/dashboard";

export async function fetchDashboardStatistics(): Promise<DashboardStatistics> {
  const { data } = await api.get<DashboardStatistics>("/api/dashboard/statistics");
  return data;
}

export async function fetchMapIssues(): Promise<MapIssueItem[]> {
  const { data } = await api.get<{ items: MapIssueItem[] }>("/api/dashboard/map");
  return data.items;
}
