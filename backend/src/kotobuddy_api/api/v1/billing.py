from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository
from kotobuddy_api.schemas.billing import BillingStatusResponse
from kotobuddy_api.services.billing.entitlements import get_billing_snapshot, start_trial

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
        is_entitled=snapshot.is_entitled,
    )
