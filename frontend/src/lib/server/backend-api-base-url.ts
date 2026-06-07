import type { NextRequest } from "next/server";

function trimTrailingSlash(value: string) {
  return value.replace(/\/$/, "");
}

function isLocalHostname(hostname: string) {
  return hostname === "localhost" || hostname === "127.0.0.1" || hostname === "::1";
}

function getConfiguredApiBaseUrl() {
  const configured = process.env.NEXT_PUBLIC_API_BASE_URL;
  if (!configured) {
    return null;
  }

  try {
    const url = new URL(configured);
    return {
      origin: url.origin,
      hostname: url.hostname.toLowerCase(),
      pathname: url.pathname,
    };
  } catch {
    return null;
  }
}

export function resolveBackendApiBaseUrl(request: NextRequest) {
  const configured = getConfiguredApiBaseUrl();
  if (configured && !isLocalHostname(configured.hostname)) {
    return trimTrailingSlash(`${configured.origin}${configured.pathname}`);
  }

  const forwardedHost = request.headers.get("x-forwarded-host");
  const currentHost = (forwardedHost || request.nextUrl.host || "").toLowerCase();
  const forwardedProto = request.headers.get("x-forwarded-proto");
  const currentProtocol = forwardedProto || request.nextUrl.protocol.replace(":", "") || "https";

  if (currentHost) {
    let frontendHost = currentHost;
    if (frontendHost.startsWith("www.")) {
      frontendHost = frontendHost.slice(4);
    }
    if (!frontendHost.startsWith("api.") && !isLocalHostname(frontendHost)) {
      return `${currentProtocol}://api.${frontendHost}/api/v1`;
    }
  }

  if (configured) {
    return trimTrailingSlash(`${configured.origin}${configured.pathname}`);
  }

  return "http://localhost:8000/api/v1";
}
