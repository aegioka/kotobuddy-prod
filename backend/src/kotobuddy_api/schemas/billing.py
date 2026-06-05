from pydantic import BaseModel


class BillingStatusResponse(BaseModel):
    has_active_subscription: bool
    plan_name: str | None = None
