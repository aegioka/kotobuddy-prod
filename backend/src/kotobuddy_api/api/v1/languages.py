from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def list_languages() -> dict[str, list[dict[str, str]]]:
    return {"items": [{"code": "ja", "name": "Japanese"}]}
