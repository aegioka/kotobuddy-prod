"use client";

import { useBillingStatus, useStartTrial } from "@/features/billing/hooks/use-billing-status";
import { ApiClientError } from "@/lib/api-client/errors";

function formatEndsAt(value: string | null) {
  if (!value) {
    return null;
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
  }).format(new Date(value));
}

export default function BillingSettingsPage() {
  const billingQuery = useBillingStatus();
  const startTrialMutation = useStartTrial();

  const error = startTrialMutation.error;
  const errorMessage =
    error instanceof ApiClientError
      ? error.message
      : error
        ? "Something went wrong while starting your trial."
        : null;

  async function handleStartTrial() {
    await startTrialMutation.mutateAsync();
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
          Refresh the page to try again. The Stripe subscription flow will be wired in the next billing story.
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
            ? `Your trial is active through ${endsAt}. Stripe checkout and subscription management will be connected next.`
            : "Your access is active. Stripe checkout and customer portal wiring will be connected next."
          : "You are signed in, but your study access is inactive until the trial or paid subscription flow is active."}
      </p>
      <section className="dashboard-gate">
        <p className="dashboard-gate__eyebrow">Access state</p>
        <h2 className="dashboard-gate__title">Current status: {billingQuery.data.status}</h2>
        {endsAt ? (
          <p className="dashboard-gate__body">Current access window ends on {endsAt}.</p>
        ) : null}
        {errorMessage ? <p className="auth-form__error">{errorMessage}</p> : null}
        {billingQuery.data.canStartTrial ? (
          <div className="dashboard-gate__actions">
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
          </div>
        ) : null}
      </section>
    </main>
  );
}
