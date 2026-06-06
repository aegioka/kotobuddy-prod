from fastapi import APIRouter, Depends, status

from kotobuddy_api.api.dependencies.billing import require_active_entitlement
from kotobuddy_api.api.errors.handlers import ApiError

router = APIRouter()


@router.get("")
async def list_cards(
    _entitlement=Depends(require_active_entitlement),
) -> dict[str, str]:
    raise ApiError(
        code="feature_not_implemented",
        message="Flashcard listing is not implemented yet.",
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
    )
