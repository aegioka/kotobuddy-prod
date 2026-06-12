function getEnv(name: string, fallback: string): string {
  const value = process.env[name];

  return value || fallback;
}

function trimTrailingSlash(value: string): string {
  return value.replace(/\/$/, "");
}

function isLocalHostname(hostname: string): boolean {
  return hostname === "localhost" || hostname === "127.0.0.1" || hostname === "::1";
}

function deriveApiOriginFromWindow(): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  const { protocol, hostname } = window.location;
  const normalizedHostname = hostname.toLowerCase();
  if (!normalizedHostname || isLocalHostname(normalizedHostname)) {
    return `${protocol}//${normalizedHostname || "localhost"}:8000/api/v1`;
  }

  const frontendHost = normalizedHostname.startsWith("www.")
    ? normalizedHostname.slice(4)
    : normalizedHostname;

  return `${protocol}//api.${frontendHost}/api/v1`;
}

export function resolveBrowserApiBaseUrl(): string {
  const configured = trimTrailingSlash(getEnv("NEXT_PUBLIC_API_BASE_URL", "http://localhost:8000/api/v1"));

  try {
    const parsed = new URL(configured);
    if (!isLocalHostname(parsed.hostname.toLowerCase())) {
      return configured;
    }
  } catch {
    return configured;
  }

  return deriveApiOriginFromWindow() ?? configured;
}

export const env = {
  sessionCookieName:
    process.env.NEXT_PUBLIC_SESSION_COOKIE_NAME ?? "kotobuddy_session",
};
