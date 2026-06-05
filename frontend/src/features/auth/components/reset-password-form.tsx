"use client";

import Link from "next/link";
import { FormEvent, useState, useTransition } from "react";

import { completePasswordReset } from "@/features/auth/api/auth-client";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

type ResetPasswordFormProps = {
  token?: string;
};

export function ResetPasswordForm({ token }: ResetPasswordFormProps) {
  const [isPending, startTransition] = useTransition();
  const [password, setPassword] = useState("");
  const [formError, setFormError] = useState<string | null>(null);
  const [isSubmitted, setIsSubmitted] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);

    if (!token) {
      setFormError("This reset link is missing or invalid.");
      return;
    }

    try {
      await completePasswordReset({
        token,
        password,
      });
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
        <p className="auth-status-card__title">Password updated.</p>
        <p className="auth-status-card__body">
          Your local password has been replaced. Sign in again to continue.
        </p>
        <Link href={routes.login}>Go to login</Link>
      </div>
    );
  }

  return (
    <form className="auth-form" onSubmit={handleSubmit}>
      <label className="auth-field" htmlFor="reset-password">
        <span className="auth-field__label">New password</span>
        <input
          id="reset-password"
          className="auth-input"
          autoComplete="new-password"
          minLength={8}
          type="password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          required
        />
      </label>

      {formError ? <p className="auth-form__error">{formError}</p> : null}

      <button className="auth-submit" disabled={isPending} type="submit">
        {isPending ? "Updating..." : "Set new password"}
      </button>

      <div className="auth-form__footer">
        <p className="auth-form__prompt">
          Need a fresh link? <Link href={routes.forgotPassword}>Request another reset</Link>
        </p>
      </div>
    </form>
  );
}
