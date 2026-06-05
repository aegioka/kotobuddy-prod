export type BillingStatus = {
  status: "inactive" | "trialing" | "active" | "past_due" | "canceled" | "expired";
  canStartTrial: boolean;
  currentPeriodEndsAt: string | null;
  hasStripeCustomer: boolean;
  isEntitled: boolean;
};
