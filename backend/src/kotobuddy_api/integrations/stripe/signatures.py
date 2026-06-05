from __future__ import annotations

from typing import Any

import stripe

from kotobuddy_api.integrations.stripe.client import (
    StripeConfigurationError,
    StripeIntegrationError,
)


def construct_stripe_event(
    *,
    payload: bytes,
    signature: str | None,
    webhook_secret: str | None,
) -> Any:
    if not webhook_secret:
        raise StripeConfigurationError("Stripe billing is not configured.")

    if not signature:
        raise StripeIntegrationError("Stripe webhook signature was missing.")

    try:
        return stripe.Webhook.construct_event(payload, signature, webhook_secret)
    except stripe.SignatureVerificationError as exc:
        raise StripeIntegrationError("Stripe webhook signature verification failed.") from exc
    except ValueError as exc:
        raise StripeIntegrationError("Stripe webhook payload was invalid.") from exc
