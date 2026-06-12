"use client";

import {
  useCancelBillingAccess,
  useCreateCheckoutSession,
  useCreateCustomerPortalSession,
  useBillingStatus,
  useStartTrial,
} from "@/features/billing/hooks/use-billing-status";
import { ApiClientError } from "@/lib/api-client/errors";

function formatEndsAt(value: string | null) {
  if (!value) {
    return null;
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
  }).format(new Date(value));
}

export function BillingSettingsPanel({
  checkoutState,
}: {
  checkoutState?: string;
}) {
  const billingQuery = useBillingStatus();
  const startTrialMutation = useStartTrial();
  const cancelAccessMutation = useCancelBillingAccess();
  const checkoutMutation = useCreateCheckoutSession();
  const portalMutation = useCreateCustomerPortalSession();

  const error =
    startTrialMutation.error ??
    cancelAccessMutation.error ??
    checkoutMutation.error ??
    portalMutation.error;
  const errorMessage =
    error instanceof ApiClientError
      ? error.message
      : error instanceof Error && error.message
        ? error.message
      : error
        ? "Something went wrong while updating your billing flow."
        : null;

  async function handleStartTrial() {
    await startTrialMutation.mutateAsync();
  }

  async function handleCancelAccess() {
    const confirmed = window.confirm(
      "End your free trial now? This will immediately remove study access for this account.",
    );
    if (!confirmed) {
      return;
    }

    await cancelAccessMutation.mutateAsync();
  }

  async function handleCheckout() {
    const result = await checkoutMutation.mutateAsync();
    window.location.assign(result.url);
  }

  async function handlePortal() {
    const result = await portalMutation.mutateAsync();
    window.location.assign(result.url);
  }

  if (billingQuery.isLoading) {
    return (
      <main>
        <p className="app-shell__eyebrow">Billing</p>
        <h1>Loading billing status.</h1>
      </main>
    );
  }

  if (billingQuery.isError || !billingQuery.data) {
    return (
      <main>
        <p className="app-shell__eyebrow">Billing</p>
        <h1>Billing status is unavailable.</h1>
        <p className="page-copy">
          Refresh the page to try again. The Stripe subscription flow can only continue once billing status is available.
        </p>
      </main>
    );
  }

  const endsAt = formatEndsAt(billingQuery.data.currentPeriodEndsAt);

  return (
    <main>
      <p className="app-shell__eyebrow">Billing</p>
      <h1>Billing settings</h1>
      <p className="page-copy">
        {billingQuery.data.isEntitled
          ? billingQuery.data.status === "trialing" && endsAt
            ? `Your trial is active through ${endsAt}. You can set up paid billing now or wait until the trial window closes.`
            : "Your access is active. Use Stripe whenever you need to update your billing method, cancel renewal, or manage subscription status."
          : "You are signed in, but your study access is inactive until the trial or paid subscription flow is active."}
      </p>
      <section className="dashboard-gate">
        <p className="dashboard-gate__eyebrow">Access state</p>
        <h2 className="dashboard-gate__title">Current status: {billingQuery.data.status}</h2>
        {checkoutState === "success" ? (
          <p className="dashboard-gate__body">
            Stripe returned you to Kotobuddy. Access will update as soon as the webhook reconciliation completes.
          </p>
        ) : null}
        {checkoutState === "canceled" ? (
          <p className="dashboard-gate__body">
            Checkout was canceled. You can restart it whenever you are ready.
          </p>
        ) : null}
        {endsAt ? (
          <p className="dashboard-gate__body">Current access window ends on {endsAt}.</p>
        ) : null}
        {billingQuery.data.status === "trialing" && !billingQuery.data.hasStripeCustomer ? (
          <p className="dashboard-gate__body">
            You can end the free trial right now from this page if you no longer want access.
          </p>
        ) : billingQuery.data.hasStripeCustomer ? (
          <p className="dashboard-gate__body">
            To stop future charges or change your billing method, use the Stripe management portal below.
          </p>
        ) : (
          <p className="dashboard-gate__body">
            Once checkout is complete, Stripe will be where you manage payment details and cancellation.
          </p>
        )}
        {errorMessage ? <p className="auth-form__error">{errorMessage}</p> : null}
        <div className="dashboard-gate__actions">
          {billingQuery.data.canStartTrial ? (
            <button
              className="auth-submit"
              disabled={startTrialMutation.isPending}
              onClick={() => {
                void handleStartTrial();
              }}
              type="button"
            >
              {startTrialMutation.isPending ? "Starting trial..." : "Start seven-day trial"}
            </button>
          ) : null}
          {billingQuery.data.status === "trialing" && !billingQuery.data.hasStripeCustomer ? (
            <button
              className="danger-button"
              disabled={cancelAccessMutation.isPending}
              onClick={() => {
                void handleCancelAccess();
              }}
              type="button"
            >
              {cancelAccessMutation.isPending ? "Ending trial..." : "End free trial now"}
            </button>
          ) : null}
          {!billingQuery.data.isEntitled || billingQuery.data.status === "trialing" ? (
            <button
              className="button-link button-link--secondary"
              disabled={checkoutMutation.isPending}
              onClick={() => {
                void handleCheckout();
              }}
              type="button"
            >
              {checkoutMutation.isPending ? "Opening Stripe..." : "Open subscription checkout"}
            </button>
          ) : null}
          {billingQuery.data.hasStripeCustomer ? (
            <button
              className="button-link button-link--secondary"
              disabled={portalMutation.isPending}
              onClick={() => {
                void handlePortal();
              }}
              type="button"
            >
              {portalMutation.isPending
                ? "Opening Stripe..."
                : "Manage billing method or cancel subscription"}
            </button>
          ) : null}
        </div>
      </section>
    </main>
  );
}
