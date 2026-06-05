import { httpClient } from "@/lib/api-client/http-client";

import type {
  AuthSessionResponse,
  ForgotPasswordRequest,
  ForgotPasswordResponse,
  LoginRequest,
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
