from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.repositories.subscriptions import SubscriptionRepository
from kotobuddy_api.services.billing.entitlements import BillingSnapshot, require_entitlement


async def require_active_entitlement(
    user_id: str = Depends(require_authenticated_user_id),
    session: AsyncSession = Depends(db_session),
) -> BillingSnapshot:
    return await require_entitlement(
        SubscriptionRepository(session),
        user_id=user_id,
    )
