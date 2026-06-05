from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class BillingSchemaModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
    )


class BillingStatusResponse(BillingSchemaModel):
    status: Literal["inactive", "trialing", "active", "past_due", "canceled", "expired"]
    current_period_ends_at: datetime | None
    can_start_trial: bool
    has_stripe_customer: bool
    is_entitled: bool


class BillingRedirectResponse(BillingSchemaModel):
    url: str
