from fastapi import APIRouter, Depends

from kotobuddy_api.api.dependencies.billing import require_active_entitlement

router = APIRouter()


@router.get("/due")
async def due_reviews(
    _entitlement=Depends(require_active_entitlement),
) -> dict[str, str]:
    return {"status": "not_implemented"}
