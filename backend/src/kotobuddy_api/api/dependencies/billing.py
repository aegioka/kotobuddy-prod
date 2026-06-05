from fastapi import HTTPException, status


async def require_active_entitlement() -> None:
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Billing entitlement checks have not been implemented yet.",
    )
