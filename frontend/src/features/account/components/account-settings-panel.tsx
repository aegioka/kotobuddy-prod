"use client";

import Link from "next/link";

import {
  useAccountSettings,
  useRequestPasswordResetForCurrentUser,
} from "@/features/account/hooks/use-account-settings";
import {
  useBillingStatus,
  useCancelBillingAccess,
  useCreateCustomerPortalSession,
  useStartTrial,
} from "@/features/billing/hooks/use-billing-status";
import { LogoutButton } from "@/features/auth/components/logout-button";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

function formatDate(value: string | null) {
  if (!value) {
    return null;
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
  }).format(new Date(value));
}

function describeAuthMethod({
  hasPasswordLogin,
  authProviders,
}: {
  hasPasswordLogin: boolean;
  authProviders: string[];
}) {
  const hasGoogle = authProviders.includes("google");

  if (hasPasswordLogin && hasGoogle) {
    return "Email/password and Google sign-in";
  }

  if (hasPasswordLogin) {
    return "Email/password";
  }

  if (hasGoogle) {
    return "Google sign-in";
  }

  return "Unknown";
}

export function AccountSettingsPanel() {
  const accountQuery = useAccountSettings();
  const billingQuery = useBillingStatus();
  const cancelAccessMutation = useCancelBillingAccess();
  const portalMutation = useCreateCustomerPortalSession();
  const startTrialMutation = useStartTrial();
  const passwordResetMutation = useRequestPasswordResetForCurrentUser();

  const accountError =
    accountQuery.error instanceof ApiClientError
      ? accountQuery.error.message
      : accountQuery.error
        ? "We could not load your account settings."
        : null;
  const billingError =
    billingQuery.error instanceof ApiClientError
      ? billingQuery.error.message
      : billingQuery.error
        ? "We could not load your billing details."
        : null;
  const actionError =
    portalMutation.error instanceof ApiClientError
      ? portalMutation.error.message
        : startTrialMutation.error instanceof ApiClientError
          ? startTrialMutation.error.message
          : cancelAccessMutation.error instanceof ApiClientError
            ? cancelAccessMutation.error.message
        : passwordResetMutation.error instanceof ApiClientError
          ? passwordResetMutation.error.message
          : portalMutation.error ||
              startTrialMutation.error ||
              cancelAccessMutation.error ||
              passwordResetMutation.error
            ? "Something went wrong while updating your account."
            : null;

  async function handleOpenPortal() {
    const result = await portalMutation.mutateAsync();
    window.location.assign(result.url);
  }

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

  async function handlePasswordReset(email: string) {
    await passwordResetMutation.mutateAsync(email);
  }

  if (accountQuery.isLoading) {
    return (
      <main>
        <p className="app-shell__eyebrow">Settings</p>
        <h1>Loading account settings.</h1>
      </main>
    );
  }

  if (accountQuery.isError || !accountQuery.data) {
    return (
      <main>
        <p className="app-shell__eyebrow">Settings</p>
        <h1>Account settings are unavailable.</h1>
        <p className="page-copy">
          {accountError || "Refresh the page and try again. If the problem continues, return to the dashboard and retry."}
        </p>
      </main>
    );
  }

  const account = accountQuery.data;
  const authMethod = describeAuthMethod(account);
  const joinedDate = formatDate(account.createdAt);
  const billingEndsAt = formatDate(billingQuery.data?.currentPeriodEndsAt ?? null);

  return (
    <main className="account-settings">
      <div className="account-settings__header">
        <p className="app-shell__eyebrow">Settings</p>
        <h1>Account settings</h1>
        <p className="page-copy">
          Keep your sign-in method, trial access, and billing path in one place.
        </p>
      </div>

      <div className="account-settings__grid">
        <section className="account-settings__card">
          <p className="account-settings__eyebrow">Profile</p>
          <h2 className="account-settings__title">
            {account.displayName || "Kotobuddy account"}
          </h2>
          <dl className="account-settings__meta">
            <div>
              <dt>Email</dt>
              <dd>{account.email}</dd>
            </div>
            <div>
              <dt>Sign-in method</dt>
              <dd>{authMethod}</dd>
            </div>
            <div>
              <dt>Connected providers</dt>
              <dd>{account.authProviders.length ? account.authProviders.join(", ") : "None"}</dd>
            </div>
            <div>
              <dt>Joined</dt>
              <dd>{joinedDate || "Just now"}</dd>
            </div>
          </dl>
        </section>

        <section className="account-settings__card">
          <p className="account-settings__eyebrow">Sign-in and recovery</p>
          <h2 className="account-settings__title">Authentication</h2>
          {account.hasPasswordLogin ? (
            <>
              <p className="account-settings__copy">
                Password login is enabled for this account. If you want to rotate it, Kotobuddy can email you a reset link.
              </p>
              {passwordResetMutation.isSuccess ? (
                <div className="auth-status-card">
                  <p className="auth-status-card__title">Reset link sent.</p>
                  <p className="auth-status-card__body">
                    Check your email for the password reset link.
                  </p>
                </div>
              ) : null}
              <div className="account-settings__actions">
                <button
                  className="button-link button-link--secondary"
                  disabled={passwordResetMutation.isPending}
                  onClick={() => {
                    void handlePasswordReset(account.email);
                  }}
                  type="button"
                >
                  {passwordResetMutation.isPending
                    ? "Sending reset link..."
                    : "Email me a reset link"}
                </button>
              </div>
            </>
          ) : (
            <>
              <p className="account-settings__copy">
                This account signs in through Google. Password login is not enabled, so there is no password to reset here.
              </p>
              <div className="auth-status-card">
                <p className="auth-status-card__title">Google-managed login</p>
                <p className="auth-status-card__body">
                  Continue using Google sign-in for this account. Billing and study access still work normally.
                </p>
              </div>
            </>
          )}
        </section>

        <section className="account-settings__card account-settings__card--wide">
          <p className="account-settings__eyebrow">Access and billing</p>
          <h2 className="account-settings__title">Subscription state</h2>
          {billingQuery.isLoading ? (
            <p className="account-settings__copy">Checking your current access state.</p>
          ) : billingQuery.isError || !billingQuery.data ? (
            <>
              <p className="account-settings__copy">
                {billingError || "Billing status is temporarily unavailable."}
              </p>
              <div className="account-settings__actions">
                <Link className="button-link button-link--secondary" href={routes.billingSettings}>
                  Open billing settings
                </Link>
              </div>
            </>
          ) : (
            <>
              <p className="account-settings__copy">
                {billingQuery.data.isEntitled
                  ? billingQuery.data.status === "trialing" && billingEndsAt
                    ? `Your trial is active through ${billingEndsAt}. You can keep reading now and set up paid billing whenever you are ready.`
                    : "Your access is active. Use the Stripe billing tools whenever you need to manage payment details, cancellation, or subscription status."
                  : "Your access is currently inactive. Start the trial or reopen billing to recover the study workspace."}
              </p>
              <p className="account-settings__copy">
                {billingQuery.data.hasStripeCustomer
                  ? "Stripe handles billing-method changes, cancellation, and reactivation from the hosted billing portal."
                  : billingQuery.data.status === "trialing"
                    ? "You can end the free trial directly from this page at any time."
                    : "Once checkout is complete, Stripe will become the place to update your billing method or cancel later."}
              </p>
              <dl className="account-settings__meta">
                <div>
                  <dt>Status</dt>
                  <dd>{billingQuery.data.status}</dd>
                </div>
                <div>
                  <dt>Access window</dt>
                  <dd>{billingEndsAt || "Not active yet"}</dd>
                </div>
                <div>
                  <dt>Stripe profile</dt>
                  <dd>{billingQuery.data.hasStripeCustomer ? "Connected" : "Not connected yet"}</dd>
                </div>
              </dl>
              <div className="account-settings__actions">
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
                {billingQuery.data.hasStripeCustomer ? (
                  <button
                    className="button-link button-link--secondary"
                    disabled={portalMutation.isPending}
                    onClick={() => {
                      void handleOpenPortal();
                    }}
                    type="button"
                  >
                    {portalMutation.isPending
                      ? "Opening Stripe..."
                      : "Manage billing method and subscription"}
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
                <Link className="button-link button-link--secondary" href={routes.billingSettings}>
                  Open billing settings
                </Link>
              </div>
            </>
          )}
        </section>

        <section className="account-settings__card">
          <p className="account-settings__eyebrow">Session</p>
          <h2 className="account-settings__title">Log out</h2>
          <p className="account-settings__copy">
            End the current session on this device and return to the public landing page.
          </p>
          <div className="account-settings__actions">
            <LogoutButton className="button-link button-link--secondary" />
          </div>
        </section>
      </div>

      {actionError ? <p className="auth-form__error">{actionError}</p> : null}
    </main>
  );
}
