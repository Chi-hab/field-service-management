import { jwtDecode } from "jwt-decode";

const ACCESS_KEY = "fsm.access";
const REFRESH_KEY = "fsm.refresh";

export interface JwtPayload {
  user_id: string;
  role: "ADMIN" | "DISPATCHER" | "TECHNICIAN" | "CUSTOMER";
  email: string;
  exp: number;
}

export const tokenStore = {
  getAccess(): string | null {
    return localStorage.getItem(ACCESS_KEY);
  },
  getRefresh(): string | null {
    return localStorage.getItem(REFRESH_KEY);
  },
  set(access: string, refresh?: string): void {
    localStorage.setItem(ACCESS_KEY, access);
    if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
  },
  clear(): void {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};

export function decodeAccess(): JwtPayload | null {
  const token = tokenStore.getAccess();
  if (!token) return null;
  try {
    return jwtDecode<JwtPayload>(token);
  } catch {
    return null;
  }
}

export function isAccessExpired(skewSeconds = 30): boolean {
  const payload = decodeAccess();
  if (!payload?.exp) return true;
  return payload.exp * 1000 < Date.now() + skewSeconds * 1000;
}
