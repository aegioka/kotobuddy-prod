import { resolveBrowserApiBaseUrl } from "@/lib/config/env";
import { httpClient } from "@/lib/api-client/http-client";

import type {
  AuthSessionResponse,
  ForgotPasswordRequest,
  ForgotPasswordResponse,
  LoginRequest,
  LogoutResponse,
  RegisterRequest,
  ResetPasswordRequest,
  ResetPasswordResponse,
} from "@/features/auth/types";

export function registerLocalAccount(payload: RegisterRequest) {
  return httpClient<AuthSessionResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function loginLocalAccount(payload: LoginRequest) {
  return httpClient<AuthSessionResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function requestPasswordReset(payload: ForgotPasswordRequest) {
  return httpClient<ForgotPasswordResponse>("/auth/forgot-password", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function completePasswordReset(payload: ResetPasswordRequest) {
  return httpClient<ResetPasswordResponse>("/auth/reset-password", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function logoutLocalSession() {
  return httpClient<LogoutResponse>("/auth/logout", {
    method: "POST",
  });
}

export function buildGoogleSignInUrl({
  entry,
  redirectTo,
}: {
  entry: "login" | "register";
  redirectTo?: string;
}) {
  const url = new URL(`${resolveBrowserApiBaseUrl()}/auth/google/start`);
  const searchParams = new URLSearchParams(url.search);
  searchParams.set("entry", entry);
  searchParams.set("redirectTo", redirectTo || "/dashboard");
  url.search = searchParams.toString();
  return url.toString();
}
