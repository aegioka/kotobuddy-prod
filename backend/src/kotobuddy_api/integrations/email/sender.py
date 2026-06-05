from __future__ import annotations

from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class PasswordResetEmailPayload:
    recipient_email: str
    reset_link: str


@dataclass(frozen=True, slots=True)
class EmailDeliveryResult:
    status: str = "queued"


async def send_password_reset_email(
    payload: PasswordResetEmailPayload,
) -> EmailDeliveryResult:
    logger.info(
        "Prepared password reset email",
        extra={
            "recipient_email": payload.recipient_email,
        },
    )
    return EmailDeliveryResult()
