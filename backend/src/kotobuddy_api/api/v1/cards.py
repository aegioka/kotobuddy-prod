from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_cards() -> dict[str, str]:
    return {"status": "not_implemented"}
