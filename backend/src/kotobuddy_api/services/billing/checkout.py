from __future__ import annotations

from starlette import status

from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.config.settings import Settings
from kotobuddy_api.integrations.stripe.client import (
    StripeConfigurationError,
    StripeIntegrationError,
    StripeMissingCustomerError,
    create_checkout_session,
)
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository
from kotobuddy_api.repositories.users import UserRepository


async def create_checkout_redirect(
    user_repository: UserRepository,
    subscription_repository: SubscriptionRepository,
    *,
    user_id: str,
    settings: Settings,
) -> str:
    user = await user_repository.get_by_id(user_id)
    if user is None:
        raise ApiError(
            code="user_not_found",
            message="The current user could not be found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    subscription = await subscription_repository.get_by_user_id(user_id)
    success_url = f"{settings.frontend_url.rstrip('/')}/settings/billing?checkout=success"
    cancel_url = f"{settings.frontend_url.rstrip('/')}/settings/billing?checkout=canceled"

    try:
        session = create_checkout_session(
            secret_key=settings.stripe_secret_key,
            price_id=settings.stripe_price_id,
            customer_id=subscription.stripe_customer_id if subscription else None,
            customer_email=user.email,
            user_id=user_id,
            success_url=success_url,
            cancel_url=cancel_url,
        )
    except StripeMissingCustomerError:
        if subscription is None or not subscription.stripe_customer_id:
            raise ApiError(
                code="billing_checkout_failed",
                message="Stripe checkout could not be started.",
                status_code=status.HTTP_502_BAD_GATEWAY,
            )

        await subscription_repository.update_stripe_fields(
            subscription,
            stripe_customer_id=None,
            stripe_subscription_id=None,
            stripe_price_id=None,
        )
        session = create_checkout_session(
            secret_key=settings.stripe_secret_key,
            price_id=settings.stripe_price_id,
            customer_id=None,
            customer_email=user.email,
            user_id=user_id,
            success_url=success_url,
            cancel_url=cancel_url,
        )
    except StripeConfigurationError as exc:
        raise ApiError(
            code="billing_unavailable",
            message="Stripe billing is not configured yet.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        ) from exc
    except StripeIntegrationError as exc:
        raise ApiError(
            code="billing_checkout_failed",
            message="Stripe checkout could not be started.",
            status_code=status.HTTP_502_BAD_GATEWAY,
        ) from exc

    return session.url
