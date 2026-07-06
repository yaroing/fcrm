import { api } from "./api";

export interface Summary {
  total: number;
  closed: number;
  closure_rate: number;
  closure_with_response_rate: number;
  overdue_count: number;
  sla_compliance_rate: number;
  avg_resolution_hours: number;
  by_type: Record<string, number>;
  by_channel: Record<string, number>;
  by_status: Record<string, number>;
  sensitive_count?: number;
}

export interface TrendWeek {
  week_start: string;
  count: number;
  by_type: Record<string, number>;
}

export interface ProgramStat {
  program_id: string | null;
  name: string;
  count: number;
  closure_rate: number;
  avg_hours: number;
}

export async function getSummary(period?: string) {
  const { data } = await api.get<Summary>("/dashboard/summary/", {
    params: period ? { period } : {},
  });
  return data;
}

export async function getTrends() {
  const { data } = await api.get<TrendWeek[]>("/dashboard/trends/");
  return data;
}

export async function getByProgram() {
  const { data } = await api.get<ProgramStat[]>("/dashboard/by-program/");
  return data;
}

export const exportCsvUrl = "/api/v1/exports/feedbacks.csv";
export const exportPdfUrl = "/api/v1/exports/feedbacks.pdf";
