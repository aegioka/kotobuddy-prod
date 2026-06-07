from __future__ import annotations

from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.oauth_account import OAuthAccount


class OAuthAccountRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_provider_subject(
        self,
        *,
        provider: str,
        provider_subject: str,
    ) -> OAuthAccount | None:
        result = await self.session.execute(
            select(OAuthAccount).where(
                OAuthAccount.provider == provider,
                OAuthAccount.provider_subject == provider_subject,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_user_id_and_provider(
        self,
        *,
        user_id: str,
        provider: str,
    ) -> OAuthAccount | None:
        result = await self.session.execute(
            select(OAuthAccount).where(
                OAuthAccount.user_id == user_id,
                OAuthAccount.provider == provider,
            )
        )
        return result.scalar_one_or_none()

    async def list_by_user_id(self, *, user_id: str) -> list[OAuthAccount]:
        result = await self.session.execute(
            select(OAuthAccount).where(OAuthAccount.user_id == user_id)
        )
        return list(result.scalars().all())

    async def create_link(
        self,
        *,
        user_id: str,
        provider: str,
        provider_subject: str,
        email: str,
    ) -> OAuthAccount:
        oauth_account = OAuthAccount(
            id=str(uuid4()),
            user_id=user_id,
            provider=provider,
            provider_subject=provider_subject,
            email=email,
        )
        self.session.add(oauth_account)
        await self.session.flush()
        return oauth_account
