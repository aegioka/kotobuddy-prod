export type CurrentUser = {
  id: string;
  email: string;
  displayName: string | null;
};

export type AuthSessionResponse = {
  user: CurrentUser;
  sessionExpiresAt: string;
};

export type RegisterRequest = {
  email: string;
  password: string;
  displayName?: string;
};

export type LoginRequest = {
  email: string;
  password: string;
};

export type ForgotPasswordRequest = {
  email: string;
};

export type ForgotPasswordResponse = {
  status: string;
};

export type ResetPasswordRequest = {
  token: string;
  password: string;
};

export type ResetPasswordResponse = {
  status: string;
};

export type LogoutResponse = {
  status: string;
};
