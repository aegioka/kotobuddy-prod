from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


class AuthSchemaModel(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        alias_generator=to_camel,
    )


class RegisterRequest(AuthSchemaModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str | None = Field(default=None, min_length=1, max_length=80)

    @field_validator("display_name")
    @classmethod
    def empty_display_name_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None

        normalized = value.strip()
        return normalized or None


class LoginRequest(AuthSchemaModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class ForgotPasswordRequest(AuthSchemaModel):
    email: EmailStr


class ForgotPasswordResponse(AuthSchemaModel):
    status: str = "reset_requested"


class ResetPasswordRequest(AuthSchemaModel):
    token: str = Field(min_length=20, max_length=512)
    password: str = Field(min_length=8, max_length=128)


class ResetPasswordResponse(AuthSchemaModel):
    status: str = "password_reset"


class AuthUserResponse(AuthSchemaModel):
    id: str
    email: EmailStr
    display_name: str | None


class AuthSessionResponse(AuthSchemaModel):
    user: AuthUserResponse
    session_expires_at: datetime


class LogoutResponse(AuthSchemaModel):
    status: str = "logged_out"


class AccountSettingsResponse(AuthSchemaModel):
    id: str
    email: EmailStr
    display_name: str | None
    has_password_login: bool
    auth_providers: list[str]
    created_at: datetime
