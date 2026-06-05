from fastapi import HTTPException, status


async def require_authenticated_user_id() -> str:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication has not been implemented yet.",
    )
