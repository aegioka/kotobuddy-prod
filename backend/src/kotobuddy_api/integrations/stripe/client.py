from __future__ import annotations

from typing import Any

import stripe


class StripeIntegrationError(Exception):
    pass


class StripeConfigurationError(StripeIntegrationError):
    pass


class StripeMissingCustomerError(StripeIntegrationError):
    pass


def require_stripe_secret_key(secret_key: str | None) -> str:
    if not secret_key:
        raise StripeConfigurationError("Stripe billing is not configured.")

    return secret_key


def require_stripe_price_id(price_id: str | None) -> str:
    if not price_id:
        raise StripeConfigurationError("Stripe billing is not configured.")

    return price_id


def _configure_stripe(secret_key: str) -> None:
    stripe.api_key = secret_key


def _is_missing_customer_error(exc: stripe.InvalidRequestError) -> bool:
    return getattr(exc, "param", None) == "customer"


def create_checkout_session(
    *,
    secret_key: str | None,
    price_id: str | None,
    customer_id: str | None,
    customer_email: str,
    user_id: str,
    success_url: str,
    cancel_url: str,
) -> Any:
    resolved_secret = require_stripe_secret_key(secret_key)
    resolved_price_id = require_stripe_price_id(price_id)
    _configure_stripe(resolved_secret)

    try:
        return stripe.checkout.Session.create(
            mode="subscription",
            client_reference_id=user_id,
            customer=customer_id,
            customer_email=None if customer_id else customer_email,
            line_items=[{"price": resolved_price_id, "quantity": 1}],
            success_url=success_url,
            cancel_url=cancel_url,
            subscription_data={"metadata": {"user_id": user_id}},
            metadata={"user_id": user_id},
        )
    except stripe.InvalidRequestError as exc:
        if _is_missing_customer_error(exc):
            raise StripeMissingCustomerError("The saved Stripe customer no longer exists.") from exc
        raise StripeIntegrationError("Stripe checkout could not be started.") from exc
    except stripe.StripeError as exc:
        raise StripeIntegrationError("Stripe checkout could not be started.") from exc


def create_billing_portal_session(
    *,
    secret_key: str | None,
    customer_id: str,
    return_url: str,
) -> Any:
    resolved_secret = require_stripe_secret_key(secret_key)
    _configure_stripe(resolved_secret)

    try:
        return stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=return_url,
        )
    except stripe.InvalidRequestError as exc:
        if _is_missing_customer_error(exc):
            raise StripeMissingCustomerError("The saved Stripe customer no longer exists.") from exc
        raise StripeIntegrationError("Stripe billing portal could not be opened.") from exc
    except stripe.StripeError as exc:
        raise StripeIntegrationError("Stripe billing portal could not be opened.") from exc
