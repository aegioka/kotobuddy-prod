from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from kotobuddy_api.api.dependencies.auth import require_authenticated_user_id
from kotobuddy_api.api.dependencies.db import db_session
from kotobuddy_api.api.errors.handlers import ApiError
from kotobuddy_api.repositories.users import UserRepository
from kotobuddy_api.schemas.auth import AuthUserResponse

router = APIRouter()


@router.get("", response_model=AuthUserResponse)
async def current_user(
    user_id: str = Depends(require_authenticated_user_id),
    session: AsyncSession = Depends(db_session),
) -> AuthUserResponse:
    user = await UserRepository(session).get_by_id(user_id)
    if user is None:
        raise ApiError(
            code="user_not_found",
            message="The current user could not be found.",
            status_code=404,
        )

    return AuthUserResponse(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
    )
