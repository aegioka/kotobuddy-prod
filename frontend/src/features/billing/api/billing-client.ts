import { httpClient } from "@/lib/api-client/http-client";

import type { BillingStatus } from "@/features/billing/types";

export function getBillingStatus() {
  return httpClient<BillingStatus>("/billing/status");
}

export function startTrial() {
  return httpClient<BillingStatus>("/billing/trial/start", {
    method: "POST",
  });
}

export function cancelBillingAccess() {
  return httpClient<BillingStatus>("/billing/cancel", {
    method: "POST",
  });
}

export function createCheckoutSession() {
  return httpClient<{ url: string }>("/billing/checkout", {
    method: "POST",
  });
}

export function createCustomerPortalSession() {
  return httpClient<{ url: string }>("/billing/portal", {
    method: "POST",
  });
}
