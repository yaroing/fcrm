import axios, { AxiosError, InternalAxiosRequestConfig } from "axios";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

const ACCESS_KEY = "fcrm_access";
const REFRESH_KEY = "fcrm_refresh";

export const tokenStore = {
  get access() {
    return localStorage.getItem(ACCESS_KEY);
  },
  get refresh() {
    return localStorage.getItem(REFRESH_KEY);
  },
  set(access: string, refresh: string) {
    localStorage.setItem(ACCESS_KEY, access);
    localStorage.setItem(REFRESH_KEY, refresh);
  },
  setAccess(access: string) {
    localStorage.setItem(ACCESS_KEY, access);
  },
  clear() {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
});

// Ajoute le Bearer token sur chaque requête authentifiée.
api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = tokenStore.access;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Rafraîchit l'access token automatiquement sur 401 (une seule tentative).
let isRefreshing = false;
api.interceptors.response.use(
  (resp) => resp,
  async (error: AxiosError) => {
    const original = error.config as InternalAxiosRequestConfig & { _retry?: boolean };
    // On tente un refresh sur 401, sauf pour les endpoints d'auth login/refresh
    // eux-mêmes (sinon boucle). /auth/me/ EST éligible : permet de restaurer la
    // session après un rechargement avec access token expiré.
    const isAuthFlow =
      original.url?.includes("/auth/login") || original.url?.includes("/auth/refresh");
    if (
      error.response?.status === 401 &&
      !original._retry &&
      tokenStore.refresh &&
      !isAuthFlow
    ) {
      original._retry = true;
      if (!isRefreshing) {
        isRefreshing = true;
        try {
          const { data } = await axios.post(`${BASE_URL}/auth/refresh/`, {
            refresh: tokenStore.refresh,
          });
          // ROTATE_REFRESH_TOKENS est actif : on stocke aussi le refresh renouvelé.
          if (data.refresh) tokenStore.set(data.access, data.refresh);
          else tokenStore.setAccess(data.access);
        } catch {
          tokenStore.clear();
          window.location.href = "/admin/login";
          return Promise.reject(error);
        } finally {
          isRefreshing = false;
        }
      }
      original.headers.Authorization = `Bearer ${tokenStore.access}`;
      return api(original);
    }
    return Promise.reject(error);
  },
);
