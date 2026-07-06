import { api, tokenStore } from "./api";
import type { TokenPair, User } from "@/types";

export async function login(username: string, password: string): Promise<User> {
  const { data } = await api.post<TokenPair>("/auth/login/", { username, password });
  tokenStore.set(data.access, data.refresh);
  return getMe();
}

export async function getMe(): Promise<User> {
  const { data } = await api.get<User>("/auth/me/");
  return data;
}

export async function logout(): Promise<void> {
  const refresh = tokenStore.refresh;
  try {
    if (refresh) await api.post("/auth/logout/", { refresh });
  } finally {
    tokenStore.clear();
  }
}
