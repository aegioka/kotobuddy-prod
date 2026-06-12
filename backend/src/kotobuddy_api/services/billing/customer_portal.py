from __future__ import annotations

from starlette import status

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.config.settings import Settings
from kotobuddy_api.integrations.stripe.client import (
    StripeConfigurationError,
    StripeIntegrationError,
    StripeMissingCustomerError,
    create_billing_portal_session,
)
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository


async def create_customer_portal_redirect(
    subscription_repository: SubscriptionRepository,
    *,
    user_id: str,
    settings: Settings,
) -> str:
    subscription = await subscription_repository.get_by_user_id(user_id)
    if subscription is None or not subscription.stripe_customer_id:
        raise ApiError(
            code="billing_portal_unavailable",
            message="There is no Stripe billing profile to manage yet.",
            status_code=status.HTTP_409_CONFLICT,
        )

    try:
        session = create_billing_portal_session(
            secret_key=settings.stripe_secret_key,
            customer_id=subscription.stripe_customer_id,
            return_url=f"{settings.frontend_url.rstrip('/')}/settings/billing",
        )
    except StripeMissingCustomerError:
        await subscription_repository.update_stripe_fields(
            subscription,
            stripe_customer_id=None,
            stripe_subscription_id=None,
            stripe_price_id=None,
        )
        raise ApiError(
            code="billing_portal_unavailable",
            message="There is no Stripe billing profile to manage yet.",
            status_code=status.HTTP_409_CONFLICT,
        ) from None
    except StripeConfigurationError as exc:
        raise ApiError(
            code="billing_unavailable",
            message="Stripe billing is not configured yet.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        ) from exc
    except StripeIntegrationError as exc:
        raise ApiError(
            code="billing_portal_failed",
            message="Stripe billing portal could not be opened.",
            status_code=status.HTTP_502_BAD_GATEWAY,
        ) from exc

    return session.url
