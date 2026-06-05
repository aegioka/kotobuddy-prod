from fastapi import APIRouter

router = APIRouter()


@router.get("/status")
async def billing_status() -> dict[str, str]:
    return {"status": "not_implemented"}
