from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_texts() -> dict[str, str]:
    return {"status": "not_implemented"}
