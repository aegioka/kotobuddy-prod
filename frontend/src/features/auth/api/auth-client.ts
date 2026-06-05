import { httpClient } from "@/lib/api-client/http-client";

import type {
  AuthSessionResponse,
  LoginRequest,
  RegisterRequest,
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
