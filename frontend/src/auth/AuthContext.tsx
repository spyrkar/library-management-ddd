import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { authApi } from "../api/endpoints";
import type { Member } from "../types";

interface AuthContextValue {
  member: Member | null;
  token: string | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [member, setMember] = useState<Member | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const storedToken = localStorage.getItem("token");
    const storedMember = localStorage.getItem("member");
    if (storedToken && storedMember) {
      setToken(storedToken);
      setMember(JSON.parse(storedMember));
    }
    setIsLoading(false);
  }, []);

  function persist(newToken: string, newMember: Member) {
    localStorage.setItem("token", newToken);
    localStorage.setItem("member", JSON.stringify(newMember));
    setToken(newToken);
    setMember(newMember);
  }

  async function login(email: string, password: string) {
    const response = await authApi.login(email, password);
    persist(response.access_token, response.member);
  }

  async function register(name: string, email: string, password: string) {
    const response = await authApi.register(name, email, password);
    persist(response.access_token, response.member);
  }

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("member");
    setToken(null);
    setMember(null);
  }

  const value = useMemo(
    () => ({ member, token, isLoading, login, register, logout }),
    [member, token, isLoading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within an AuthProvider");
  return context;
}
