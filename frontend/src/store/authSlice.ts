import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";

import { api } from "@/lib/api";
import { decodeAccess, tokenStore } from "@/lib/auth";

export type Role = "ADMIN" | "DISPATCHER" | "TECHNICIAN" | "CUSTOMER";

export interface AuthUser {
  id: string;
  email: string;
  first_name?: string;
  last_name?: string;
  role: Role;
}

export interface AuthState {
  user: AuthUser | null;
  status: "idle" | "loading" | "error";
  error: string | null;
}

const bootstrap = (): AuthState => {
  const payload = decodeAccess();
  return {
    user: payload
      ? { id: payload.user_id, email: payload.email, role: payload.role }
      : null,
    status: "idle",
    error: null,
  };
};

interface LoginArgs { email: string; password: string }

export const loginThunk = createAsyncThunk<AuthUser, LoginArgs, { rejectValue: string }>(
  "auth/login",
  async ({ email, password }, { rejectWithValue }) => {
    try {
      const { data } = await api.post<{ access: string; refresh: string; user: AuthUser }>(
        "/auth/login/",
        { email, password },
      );
      tokenStore.set(data.access, data.refresh);
      return data.user;
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail ??
        "Login failed";
      return rejectWithValue(typeof msg === "string" ? msg : JSON.stringify(msg));
    }
  },
);

export const logoutThunk = createAsyncThunk("auth/logout", async () => {
  tokenStore.clear();
});

const slice = createSlice({
  name: "auth",
  initialState: bootstrap(),
  reducers: {
    setUser(state, action: PayloadAction<AuthUser | null>) {
      state.user = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loginThunk.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })
      .addCase(loginThunk.fulfilled, (state, action) => {
        state.status = "idle";
        state.user = action.payload;
      })
      .addCase(loginThunk.rejected, (state, action) => {
        state.status = "error";
        state.error = action.payload ?? "Login failed";
      })
      .addCase(logoutThunk.fulfilled, (state) => {
        state.user = null;
        state.status = "idle";
        state.error = null;
      });
  },
});

export const { setUser } = slice.actions;
export default slice.reducer;
