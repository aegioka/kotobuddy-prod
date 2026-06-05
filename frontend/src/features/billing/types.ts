export type BillingStatus = {
  status: "inactive" | "trialing" | "active" | "past_due" | "canceled";
  currentPeriodEndsAt: string | null;
};
