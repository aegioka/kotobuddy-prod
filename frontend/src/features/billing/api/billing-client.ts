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
