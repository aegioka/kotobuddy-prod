from __future__ import annotations

from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.db.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: str) -> User | None:
        return await self.session.get(User, user_id)

    async def create_local_user(
        self,
        *,
        email: str,
        password_hash: str,
        display_name: str | None,
    ) -> User:
        return await self.create_user(
            email=email,
            password_hash=password_hash,
            display_name=display_name,
        )

    async def create_user(
        self,
        *,
        email: str,
        password_hash: str | None,
        display_name: str | None,
    ) -> User:
        user = User(
            id=str(uuid4()),
            email=email,
            password_hash=password_hash,
            display_name=display_name,
        )
        self.session.add(user)
        await self.session.flush()
        return user

    async def update_password_hash(
        self,
        user: User,
        *,
        password_hash: str,
    ) -> None:
        user.password_hash = password_hash
        await self.session.flush()
