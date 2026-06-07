function getEnv(name: string, fallback: string): string {
  const value = process.env[name];

  return value || fallback;
}

export const env = {
  appUrl: getEnv("NEXT_PUBLIC_APP_URL", "http://localhost:3000"),
  apiBaseUrl: getEnv("NEXT_PUBLIC_API_BASE_URL", "http://localhost:8000/api/v1"),
  apiProxyBasePath: "/api/backend",
  sessionCookieName:
    process.env.NEXT_PUBLIC_SESSION_COOKIE_NAME ?? "kotobuddy_session",
};
