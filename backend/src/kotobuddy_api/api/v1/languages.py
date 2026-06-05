from fastapi import APIRouter, Depends

from kotobuddy_api.api.dependencies.billing import require_active_entitlement

router = APIRouter()


@router.get("")
async def list_languages(
    _entitlement=Depends(require_active_entitlement),
) -> dict[str, list[dict[str, str]]]:
    return {"items": [{"code": "ja", "name": "Japanese"}]}
