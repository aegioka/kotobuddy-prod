from fastapi import APIRouter

router = APIRouter()


@router.get("/due")
async def due_reviews() -> dict[str, str]:
    return {"status": "not_implemented"}
