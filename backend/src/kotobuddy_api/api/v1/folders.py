from fastapi import APIRouter, Depends

from kotobuddy_api.api.dependencies.billing import require_active_entitlement

router = APIRouter()


@router.get("")
async def list_folders(
    _entitlement=Depends(require_active_entitlement),
) -> dict[str, str]:
    return {"status": "not_implemented"}
