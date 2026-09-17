import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { api, tokenStore } from "../api/client";
import type { Tokens, User } from "../api/types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (payload: {
    username: string;
    email: string;
    password: string;
    password2: string;
  }) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!tokenStore.getAccess()) {
      setLoading(false);
      return;
    }
    api
      .get<User>("/auth/profile/")
      .then(({ data }) => setUser(data))
      .catch(() => tokenStore.clear())
      .finally(() => setLoading(false));
  }, []);

  async function adoptTokens(data: { access: string; refresh: string; user?: User }) {
    tokenStore.set(data.access, data.refresh);
    const profile = data.user ??
      (await api.get<User>("/auth/profile/")).data;
    setUser(profile);
  }

  async function login(username: string, password: string) {
    const { data } = await api.post<{ user: User } & Tokens>("/auth/login/", {
      username,
      password,
    });
    await adoptTokens(data);
  }

  async function register(payload: {
    username: string;
    email: string;
    password: string;
    password2: string;
  }) {
    const { data } = await api.post<{ user: User } & Tokens>(
      "/auth/register/",
      payload
    );
    await adoptTokens(data);
  }

  async function logout() {
    const refresh = tokenStore.getRefresh();
    try {
      if (refresh) await api.post("/auth/logout/", { refresh });
    } finally {
      tokenStore.clear();
      setUser(null);
    }
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}