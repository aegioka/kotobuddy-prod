"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState, useTransition } from "react";

import {
  buildGoogleSignInUrl,
  loginLocalAccount,
  registerLocalAccount,
} from "@/features/auth/api/auth-client";
import { ApiClientError } from "@/lib/api-client/errors";
import { routes } from "@/lib/constants/routes";

type AuthMode = "login" | "register";

type LocalAuthFormProps = {
  mode: AuthMode;
  redirectTo?: string;
  oauthError?: string;
};

type FieldErrors = {
  email?: string;
  password?: string;
  displayName?: string;
};

const modeCopy: Record<
  AuthMode,
  {
    submitLabel: string;
    footerPrompt: string;
    footerHref: string;
    footerLabel: string;
  }
> = {
  login: {
    submitLabel: "Sign in",
    footerPrompt: "Need an account?",
    footerHref: routes.register,
    footerLabel: "Start your trial",
  },
  register: {
    submitLabel: "Create account",
    footerPrompt: "Already have an account?",
    footerHref: routes.login,
    footerLabel: "Log in",
  },
};

function normalizeFieldName(value: string): keyof FieldErrors | null {
  switch (value) {
    case "email":
      return "email";
    case "password":
      return "password";
    case "displayName":
    case "display_name":
      return "displayName";
    default:
      return null;
  }
}

function getFieldErrors(error: ApiClientError): FieldErrors {
  const details = error.details;
  const errors = Array.isArray(details?.errors) ? details.errors : [];
  const fieldErrors: FieldErrors = {};

  for (const issue of errors) {
    if (!issue || typeof issue !== "object") {
      continue;
    }

    const issueRecord = issue as {
      loc?: unknown;
      msg?: unknown;
    };
    const locations = Array.isArray(issueRecord.loc) ? issueRecord.loc : [];
    const fieldName = normalizeFieldName(String(locations.at(-1) ?? ""));
    if (!fieldName || typeof issueRecord.msg !== "string") {
      continue;
    }

    fieldErrors[fieldName] = issueRecord.msg;
  }

  return fieldErrors;
}

function buildAuthRoute(baseRoute: string, redirectTo: string) {
  const searchParams = new URLSearchParams();
  if (redirectTo && redirectTo !== routes.dashboard) {
    searchParams.set("redirectTo", redirectTo);
  }

  const query = searchParams.toString();
  return query ? `${baseRoute}?${query}` : baseRoute;
}

function getOauthErrorMessage(oauthError: string | undefined) {
  if (oauthError === "google_unavailable") {
    return "Google sign-in is not available yet. Please use email and password for now.";
  }

  if (oauthError === "google_sign_in_failed") {
    return "Google sign-in could not be completed. Please try again or use email and password.";
  }

  return null;
}

export function LocalAuthForm({
  mode,
  redirectTo = routes.dashboard,
  oauthError,
}: LocalAuthFormProps) {
  const router = useRouter();
  const [isPending, startTransition] = useTransition();
  const [formError, setFormError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formState, setFormState] = useState({
    displayName: "",
    email: "",
    password: "",
  });

  const copy = modeCopy[mode];
  const oauthErrorMessage = getOauthErrorMessage(oauthError);
  const alternateAuthHref = buildAuthRoute(copy.footerHref, redirectTo);
  const googleSignInUrl = buildGoogleSignInUrl({ entry: mode, redirectTo });

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);
    setFieldErrors({});

    try {
      if (mode === "register") {
        await registerLocalAccount({
          email: formState.email,
          password: formState.password,
          displayName: formState.displayName || undefined,
        });
      } else {
        await loginLocalAccount({
          email: formState.email,
          password: formState.password,
        });
      }

      startTransition(() => {
        router.push(redirectTo);
      });
    } catch (error) {
      if (error instanceof ApiClientError) {
        if (error.code === "validation_error") {
          setFieldErrors(getFieldErrors(error));
          setFormError("Please correct the highlighted fields and try again.");
          return;
        }

        setFormError(error.message);
        return;
      }

      setFormError("Something went wrong while contacting the server.");
    }
  }

  return (
    <form className="auth-form" onSubmit={handleSubmit}>
      <a className="auth-provider-button" href={googleSignInUrl}>
        Continue with Google
      </a>

      <div aria-hidden="true" className="auth-divider">
        <span>or use your email</span>
      </div>

      {mode === "register" ? (
        <label className="auth-field" htmlFor="display-name">
          <span className="auth-field__label">Display name</span>
          <input
            id="display-name"
            className="auth-input"
            autoComplete="nickname"
            name="displayName"
            value={formState.displayName}
            onChange={(event) =>
              setFormState((current) => ({
                ...current,
                displayName: event.target.value,
              }))
            }
          />
          {fieldErrors.displayName ? (
            <span className="auth-field__error">{fieldErrors.displayName}</span>
          ) : null}
        </label>
      ) : null}

      <label className="auth-field" htmlFor="email">
        <span className="auth-field__label">Email</span>
        <input
          id="email"
          className="auth-input"
          autoComplete="email"
          name="email"
          type="email"
          value={formState.email}
          onChange={(event) =>
            setFormState((current) => ({
              ...current,
              email: event.target.value,
            }))
          }
          required
        />
        {fieldErrors.email ? (
          <span className="auth-field__error">{fieldErrors.email}</span>
        ) : null}
      </label>

      <label className="auth-field" htmlFor="password">
        <span className="auth-field__label">Password</span>
        <input
          id="password"
          className="auth-input"
          autoComplete={mode === "register" ? "new-password" : "current-password"}
          minLength={8}
          name="password"
          type="password"
          value={formState.password}
          onChange={(event) =>
            setFormState((current) => ({
              ...current,
              password: event.target.value,
            }))
          }
          required
        />
        {fieldErrors.password ? (
          <span className="auth-field__error">{fieldErrors.password}</span>
        ) : null}
      </label>

      {formError ?? oauthErrorMessage ? (
        <p className="auth-form__error">{formError ?? oauthErrorMessage}</p>
      ) : null}

      <button className="auth-submit" disabled={isPending} type="submit">
        {isPending ? "Working..." : copy.submitLabel}
      </button>

      <div className="auth-form__footer">
        <p className="auth-form__prompt">
          {copy.footerPrompt}{" "}
          <Link href={alternateAuthHref}>{copy.footerLabel}</Link>
        </p>
        {mode === "login" ? (
          <Link href={buildAuthRoute(routes.forgotPassword, redirectTo)}>Forgot your password?</Link>
        ) : null}
      </div>
    </form>
  );
}
