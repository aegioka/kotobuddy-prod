from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_folders() -> dict[str, str]:
    return {"status": "not_implemented"}
