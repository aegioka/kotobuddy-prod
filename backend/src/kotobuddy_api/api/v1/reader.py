from fastapi import APIRouter

router = APIRouter()


@router.post("/analyze")
async def analyze_text() -> dict[str, str]:
    return {"status": "not_implemented"}
