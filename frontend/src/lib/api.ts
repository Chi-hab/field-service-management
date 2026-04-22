/**
 * Axios instance with JWT auto-refresh.
 *
 * On a 401:
 *   - If a refresh is already in-flight, the failed request queues on it.
 *   - Otherwise we call /auth/refresh/ once; success retries every queued
 *     request with the new access token; failure logs out.
 */
import axios, { AxiosError, AxiosRequestConfig, InternalAxiosRequestConfig } from "axios";

import { tokenStore } from "@/lib/auth";

const baseURL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export const api = axios.create({
  baseURL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const access = tokenStore.getAccess();
  if (access) {
    config.headers.set("Authorization", `Bearer ${access}`);
  }
  return config;
});

type Pending = {
  resolve: (token: string) => void;
  reject: (err: unknown) => void;
};

let refreshing: Promise<string> | null = null;
let queue: Pending[] = [];

function flushQueue(error: unknown, token: string | null = null): void {
  queue.forEach(({ resolve, reject }) => (error ? reject(error) : resolve(token!)));
  queue = [];
}

async function refreshAccessToken(): Promise<string> {
  const refresh = tokenStore.getRefresh();
  if (!refresh) throw new Error("No refresh token");
  const response = await axios.post<{ access: string; refresh?: string }>(
    `${baseURL}/auth/refresh/`,
    { refresh },
    { headers: { "Content-Type": "application/json" } },
  );
  const { access, refresh: rotated } = response.data;
  tokenStore.set(access, rotated ?? refresh);
  return access;
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined;
    if (!original || error.response?.status !== 401 || original._retry) {
      return Promise.reject(error);
    }

    // Don't try to refresh a failed refresh request.
    if (original.url?.includes("/auth/refresh/")) {
      tokenStore.clear();
      return Promise.reject(error);
    }

    original._retry = true;

    if (!refreshing) {
      refreshing = refreshAccessToken()
        .then((token) => {
          flushQueue(null, token);
          return token;
        })
        .catch((err) => {
          flushQueue(err, null);
          tokenStore.clear();
          window.dispatchEvent(new CustomEvent("fsm:auth:logout"));
          throw err;
        })
        .finally(() => {
          refreshing = null;
        });
    }

    try {
      const token = await new Promise<string>((resolve, reject) => {
        queue.push({ resolve, reject });
      });
      original.headers.set("Authorization", `Bearer ${token}`);
      return api(original as AxiosRequestConfig);
    } catch (err) {
      return Promise.reject(err);
    }
  },
);
