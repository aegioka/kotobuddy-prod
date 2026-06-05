from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def current_user() -> dict[str, str]:
    return {"status": "not_implemented"}
