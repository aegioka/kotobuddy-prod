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
