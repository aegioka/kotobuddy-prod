from fastapi import APIRouter, Depends, Header, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.config.settings import get_settings
from kotobuddy_api.integrations.stripe.client import (
    StripeConfigurationError,
    StripeIntegrationError,
)
from kotobuddy_api.integrations.stripe.signatures import construct_stripe_event
from kotobuddy_api.repositories.stripe_events import StripeEventRepository
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository
from kotobuddy_api.repositories.users import UserRepository
from kotobuddy_api.schemas.billing import BillingRedirectResponse, BillingStatusResponse
from kotobuddy_api.services.billing.checkout import create_checkout_redirect
from kotobuddy_api.services.billing.customer_portal import create_customer_portal_redirect
from kotobuddy_api.services.billing.entitlements import get_billing_snapshot, start_trial
from kotobuddy_api.services.billing.entitlements import cancel_access
from kotobuddy_api.services.billing.webhooks import (
    build_webhook_success_response,
    process_stripe_event,
)

router = APIRouter()


@router.get("/status", response_model=BillingStatusResponse)
async def billing_status(
    user_id: str = Depends(require_authenticated_user_id),
    session: AsyncSession = Depends(db_session),
) -> BillingStatusResponse:
    snapshot = await get_billing_snapshot(SubscriptionRepository(session), user_id=user_id)
    return BillingStatusResponse(
        status=snapshot.status,
        current_period_ends_at=snapshot.current_period_ends_at,
        can_start_trial=snapshot.can_start_trial,
        has_stripe_customer=snapshot.has_stripe_customer,
        is_entitled=snapshot.is_entitled,
    )


@router.post(
    "/trial/start",
    response_model=BillingStatusResponse,
    status_code=status.HTTP_201_CREATED,
)
async def activate_trial(
    user_id: str = Depends(require_authenticated_user_id),
    session: AsyncSession = Depends(db_session),
) -> BillingStatusResponse:
    snapshot = await start_trial(SubscriptionRepository(session), user_id=user_id)
    await session.commit()
    return BillingStatusResponse(
        status=snapshot.status,
        current_period_ends_at=snapshot.current_period_ends_at,
        can_start_trial=snapshot.can_start_trial,
        has_stripe_customer=snapshot.has_stripe_customer,
        is_entitled=snapshot.is_entitled,
    )


@router.post("/cancel", response_model=BillingStatusResponse)
async def cancel_billing_access(
    user_id: str = Depends(require_authenticated_user_id),
    session: AsyncSession = Depends(db_session),
) -> BillingStatusResponse:
    snapshot = await cancel_access(SubscriptionRepository(session), user_id=user_id)
    await session.commit()
    return BillingStatusResponse(
        status=snapshot.status,
        current_period_ends_at=snapshot.current_period_ends_at,
        can_start_trial=snapshot.can_start_trial,
        has_stripe_customer=snapshot.has_stripe_customer,
        is_entitled=snapshot.is_entitled,
    )


@router.post("/checkout", response_model=BillingRedirectResponse)
async def create_checkout(
    user_id: str = Depends(require_authenticated_user_id),
    session: AsyncSession = Depends(db_session),
) -> BillingRedirectResponse:
    settings = get_settings()
    url = await create_checkout_redirect(
        UserRepository(session),
        SubscriptionRepository(session),
        user_id=user_id,
        settings=settings,
    )
    return BillingRedirectResponse(url=url)


@router.post("/portal", response_model=BillingRedirectResponse)
async def create_customer_portal(
    user_id: str = Depends(require_authenticated_user_id),
    session: AsyncSession = Depends(db_session),
) -> BillingRedirectResponse:
    settings = get_settings()
    url = await create_customer_portal_redirect(
        SubscriptionRepository(session),
        user_id=user_id,
        settings=settings,
    )
    return BillingRedirectResponse(url=url)


@router.post("/webhooks/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: str | None = Header(default=None, alias="Stripe-Signature"),
    session: AsyncSession = Depends(db_session),
) -> dict[str, bool]:
    settings = get_settings()
    payload = await request.body()
    try:
        event = construct_stripe_event(
            payload=payload,
            signature=stripe_signature,
            webhook_secret=settings.stripe_webhook_secret,
        )
    except StripeConfigurationError as exc:
        raise ApiError(
            code="billing_unavailable",
            message="Stripe billing is not configured yet.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        ) from exc
    except StripeIntegrationError as exc:
        raise ApiError(
            code="invalid_webhook_signature",
            message="Stripe webhook verification failed.",
            status_code=status.HTTP_400_BAD_REQUEST,
        ) from exc

    processed = await process_stripe_event(
        StripeEventRepository(session),
        SubscriptionRepository(session),
        event=event,
    )
    await session.commit()
    return build_webhook_success_response(processed)
