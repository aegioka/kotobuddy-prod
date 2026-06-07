"use client";

import { useRouter } from "next/navigation";

import { DashboardCard } from "@/components/dashboard/dashboard-card";
import { useBillingStatus, useStartTrial } from "@/features/billing/hooks/use-billing-status";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

const cards = [
  {
    title: "Reader",
    description: "Paste fresh text, analyze it, and move straight into study mode.",
    href: routes.reader,
    meta: "Start here",
  },
  {
    title: "Library",
    description: "Browse saved texts and keep chapters grouped by folder.",
    href: routes.library,
    meta: "Your archive",
  },
  {
    title: "Review",
    description: "Return to due flashcards without leaving the reading workflow behind.",
    href: routes.review,
    meta: "Today",
  },
];

function formatEndsAt(value: string | null) {
  if (!value) {
    return null;
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
  }).format(new Date(value));
}

export function DashboardAccessPanel({
  redirectTo,
}: {
  redirectTo?: string;
}) {
  const router = useRouter();
  const billingQuery = useBillingStatus();
  const startTrialMutation = useStartTrial();

  const billingErrorMessage =
    billingQuery.error instanceof ApiClientError
      ? billingQuery.error.message
      : billingQuery.error
        ? "We could not load your billing status."
        : null;
  const error = startTrialMutation.error;
  const errorMessage =
    error instanceof ApiClientError
      ? error.message
      : error
        ? "Something went wrong while starting your trial."
        : null;

  async function handleStartTrial() {
    const result = await startTrialMutation.mutateAsync();
    router.push(redirectTo || (result.isEntitled ? routes.reader : routes.dashboard));
  }

  if (billingQuery.isLoading) {
    return (
      <section className="dashboard-gate">
        <p className="dashboard-gate__eyebrow">Checking access</p>
        <h1 className="dashboard-gate__title">Loading your study access.</h1>
        <p className="dashboard-gate__body">
          Kotobuddy is checking whether your trial or subscription is active.
        </p>
      </section>
    );
  }

  if (billingQuery.isError || !billingQuery.data) {
    return (
      <section className="dashboard-gate">
        <p className="dashboard-gate__eyebrow">Access status unavailable</p>
        <h1 className="dashboard-gate__title">We could not load your billing status.</h1>
        <p className="dashboard-gate__body">
          {billingErrorMessage ??
            "Refresh the page or open billing settings to recover your access state."}
        </p>
      </section>
    );
  }

  if (!billingQuery.data.isEntitled) {
    const endsAt = formatEndsAt(billingQuery.data.currentPeriodEndsAt);

    return (
      <section className="dashboard-gate">
        <p className="dashboard-gate__eyebrow">Trial required</p>
        <h1 className="dashboard-gate__title">Start your seven-day trial to open the study workspace.</h1>
        <p className="dashboard-gate__body">
          Your account is signed in, but the Reader, Library, Flashcards, and Review stay locked until trial or paid access is active.
        </p>
        {billingQuery.data.status === "expired" && endsAt ? (
          <p className="dashboard-gate__body">
            Your previous access ended on {endsAt}. The next step will be the paid billing flow once Stripe is connected.
          </p>
        ) : null}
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
          <a className="button-link button-link--secondary" href={routes.billingSettings}>
            Open billing settings
          </a>
        </div>
      </section>
    );
  }

  const endsAt = formatEndsAt(billingQuery.data.currentPeriodEndsAt);

  return (
    <>
      <p className="app-shell__eyebrow">Dashboard</p>
      <h1>Pick up where your Japanese reading left off.</h1>
      <p className="page-copy">
        {billingQuery.data.status === "trialing" && endsAt
          ? `Your trial is active through ${endsAt}. Move straight back into reading, review, and saved study routes.`
          : "Your access is active. Move straight back into reading, review, saved texts, and account controls."}
      </p>
      <section className="dashboard-grid">
        {cards.map((card) => (
          <DashboardCard key={card.href} {...card} />
        ))}
      </section>
    </>
  );
}
