import { api } from "./api";

export interface Paginated<T> {
  count: number;
  results: T[];
}

// Fabrique de service CRUD générique pour les ressources d'administration.
export function crud<T extends { id: string }>(path: string) {
  return {
    async list(): Promise<T[]> {
      const { data } = await api.get<Paginated<T> | T[]>(path);
      return Array.isArray(data) ? data : data.results;
    },
    async create(payload: Partial<T>): Promise<T> {
      const { data } = await api.post<T>(path, payload);
      return data;
    },
    async update(id: string, payload: Partial<T>): Promise<T> {
      const { data } = await api.patch<T>(`${path}${id}/`, payload);
      return data;
    },
    async remove(id: string): Promise<void> {
      await api.delete(`${path}${id}/`);
    },
  };
}

export interface ProgramRow {
  id: string;
  name: string;
  description: string;
  sla_standard_hours: number;
  sla_urgent_hours: number;
  is_active: boolean;
}
export interface KeywordRow {
  id: string;
  keyword: string;
  language: string;
  category: string;
  is_sensitive: boolean;
  is_active: boolean;
}
export interface SlaRow {
  id: string;
  feedback_type: string;
  priority: string;
  hours: number;
  is_active: boolean;
}
export interface LocationRow {
  id: string;
  name: string;
  level: string;
  is_active: boolean;
}
export interface UserRow {
  id: string;
  username: string;
  email: string;
  role: string;
  is_active: boolean;
}

export const programsApi = crud<ProgramRow>("/admin/programs/");
export const keywordsApi = crud<KeywordRow>("/admin/sensitive-keywords/");
export const slaApi = crud<SlaRow>("/admin/sla/");
export const locationsApi = crud<LocationRow>("/admin/locations/");
export const usersApi = crud<UserRow>("/admin/users/");
