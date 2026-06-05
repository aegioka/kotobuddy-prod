"use client";

import Link from "next/link";
import { FormEvent, useState, useTransition } from "react";

import { requestPasswordReset } from "@/features/auth/api/auth-client";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

export function ForgotPasswordForm() {
  const [isPending, startTransition] = useTransition();
  const [email, setEmail] = useState("");
  const [formError, setFormError] = useState<string | null>(null);
  const [isSubmitted, setIsSubmitted] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);

    try {
      await requestPasswordReset({ email });
      startTransition(() => {
        setIsSubmitted(true);
      });
    } catch (error) {
      if (error instanceof ApiClientError) {
        setFormError(error.message);
        return;
      }

      setFormError("Something went wrong while contacting the server.");
    }
  }

  if (isSubmitted) {
    return (
      <div className="auth-status-card">
        <p className="auth-status-card__title">Check your inbox if your account supports reset.</p>
        <p className="auth-status-card__body">
          If the email belongs to a local Kotobuddy account, a reset link will be prepared for delivery.
        </p>
        <Link href={routes.login}>Return to login</Link>
      </div>
    );
  }

  return (
    <form className="auth-form" onSubmit={handleSubmit}>
      <label className="auth-field" htmlFor="forgot-email">
        <span className="auth-field__label">Email</span>
        <input
          id="forgot-email"
          className="auth-input"
          autoComplete="email"
          type="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          required
        />
      </label>

      {formError ? <p className="auth-form__error">{formError}</p> : null}

      <button className="auth-submit" disabled={isPending} type="submit">
        {isPending ? "Preparing..." : "Send reset instructions"}
      </button>

      <div className="auth-form__footer">
        <p className="auth-form__prompt">
          Remembered it? <Link href={routes.login}>Back to login</Link>
        </p>
      </div>
    </form>
  );
}
