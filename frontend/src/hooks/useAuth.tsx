import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { tokenStore } from "@/services/api";
import * as authService from "@/services/auth";
import type { Role, User } from "@/types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<User>;
  logout: () => Promise<void>;
  hasRole: (...roles: Role[]) => boolean;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  // Restaure la session si un token est présent.
  useEffect(() => {
    async function restore() {
      if (tokenStore.access) {
        try {
          setUser(await authService.getMe());
        } catch {
          tokenStore.clear();
        }
      }
      setLoading(false);
    }
    restore();
  }, []);

  async function login(username: string, password: string) {
    const u = await authService.login(username, password);
    setUser(u);
    return u;
  }

  async function logout() {
    await authService.logout();
    setUser(null);
  }

  function hasRole(...roles: Role[]) {
    return !!user && roles.includes(user.role);
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, hasRole }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth doit être utilisé dans <AuthProvider>");
  return ctx;
}
