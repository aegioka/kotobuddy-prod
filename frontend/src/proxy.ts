import type { NextRequest } from "next/server";
import { NextResponse } from "next/server";

import { env } from "@/lib/config/env";
import { resolveBackendApiBaseUrl } from "@/lib/server/backend-api-base-url";

const protectedPrefixes = [
  "/dashboard",
  "/reader",
  "/library",
  "/flashcards",
  "/review",
  "/settings",
];
const studyPrefixes = ["/reader", "/library", "/flashcards", "/review"];

const authRoutes = ["/login", "/register"];

type BillingStatus = {
  status: "inactive" | "trialing" | "active" | "past_due" | "canceled" | "expired";
  isEntitled: boolean;
};

type BillingStatusLookup =
  | { kind: "ok"; data: BillingStatus }
  | { kind: "auth_missing" }
  | { kind: "unknown" };

async function fetchBillingStatus(request: NextRequest): Promise<BillingStatusLookup> {
  const cookie = request.headers.get("cookie");
  if (!cookie) {
    return { kind: "auth_missing" };
  }

  try {
    const response = await fetch(`${resolveBackendApiBaseUrl(request)}/billing/status`, {
      headers: { cookie },
      cache: "no-store",
    });
    if (response.status === 401) {
      return { kind: "auth_missing" };
    }

    if (!response.ok) {
      return { kind: "unknown" };
    }

    return { kind: "ok", data: (await response.json()) as BillingStatus };
  } catch {
    return { kind: "unknown" };
  }
}

export async function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  const hasSessionCookie = request.cookies.has(env.sessionCookieName);

  if (protectedPrefixes.some((prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`))) {
    if (hasSessionCookie) {
      const billingStatus = await fetchBillingStatus(request);
      if (billingStatus.kind === "auth_missing") {
        const loginUrl = request.nextUrl.clone();
        loginUrl.pathname = "/login";
        loginUrl.searchParams.set("redirectTo", `${pathname}${search}`);
        return NextResponse.redirect(loginUrl);
      }

      if (
        billingStatus.kind === "ok" &&
        studyPrefixes.some((prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`)) &&
        !billingStatus.data.isEntitled
      ) {
        const dashboardUrl = request.nextUrl.clone();
        dashboardUrl.pathname = "/dashboard";
        dashboardUrl.searchParams.set("redirectTo", `${pathname}${search}`);
        return NextResponse.redirect(dashboardUrl);
      }

      return NextResponse.next();
    }

    const loginUrl = request.nextUrl.clone();
    loginUrl.pathname = "/login";
    loginUrl.searchParams.set("redirectTo", `${pathname}${search}`);
    return NextResponse.redirect(loginUrl);
  }

  if (hasSessionCookie && authRoutes.includes(pathname)) {
    const billingStatus = await fetchBillingStatus(request);
    if (billingStatus.kind === "ok") {
      const appUrl = request.nextUrl.clone();
      appUrl.pathname = "/dashboard";
      appUrl.search = "";
      return NextResponse.redirect(appUrl);
    }
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
