from fastapi import APIRouter

router = APIRouter()


@router.post("/register")
async def register() -> dict[str, str]:
    return {"status": "not_implemented"}


@router.post("/login")
async def login() -> dict[str, str]:
    return {"status": "not_implemented"}


@router.post("/logout")
async def logout() -> dict[str, str]:
    return {"status": "not_implemented"}
