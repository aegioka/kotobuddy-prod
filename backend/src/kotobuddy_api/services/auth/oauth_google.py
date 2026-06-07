from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
import base64
import hashlib
import hmac
import json

from kotobuddy_api.config.settings import Settings
from kotobuddy_api.db.models.user import User
from kotobuddy_api.integrations.oauth.google import (
    GoogleOAuthError,
    GoogleOAuthProfile,
    build_google_authorization_url,
    exchange_google_code,
    fetch_google_profile,
)
from kotobuddy_api.repositories.oauth_accounts import OAuthAccountRepository
from kotobuddy_api.repositories.users import UserRepository
from kotobuddy_api.services.auth.password_auth import normalize_display_name, normalize_email

GOOGLE_PROVIDER = "google"
STATE_TTL_MINUTES = 10


@dataclass(frozen=True, slots=True)
class OAuthStatePayload:
    entry: str
    redirect_to: str
    frontend_origin: str | None
    issued_at: int


def _sign_state(body: str, *, secret: str) -> str:
    return hmac.new(secret.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()


def _urlsafe_b64encode(value: str) -> str:
    return base64.urlsafe_b64encode(value.encode("utf-8")).decode("utf-8").rstrip("=")


def _urlsafe_b64decode(value: str) -> str:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(f"{value}{padding}".encode("utf-8")).decode("utf-8")


def sanitize_redirect_to(redirect_to: str | None) -> str:
    if not redirect_to or not redirect_to.startswith("/"):
        return "/dashboard"

    if redirect_to.startswith("//"):
        return "/dashboard"

    return redirect_to


def sanitize_frontend_origin(frontend_origin: str | None) -> str | None:
    if not frontend_origin:
        return None

    try:
        from urllib.parse import urlsplit

        parsed = urlsplit(frontend_origin)
    except ValueError:
        return None

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None

    if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        return None

    return f"{parsed.scheme}://{parsed.netloc}".rstrip("/")


def sanitize_entry(entry: str | None) -> str:
    return entry if entry in {"login", "register"} else "login"


def build_oauth_state(
    *,
    entry: str,
    redirect_to: str,
    frontend_origin: str | None,
    settings: Settings,
) -> str:
    payload = OAuthStatePayload(
        entry=sanitize_entry(entry),
        redirect_to=sanitize_redirect_to(redirect_to),
        frontend_origin=sanitize_frontend_origin(frontend_origin),
        issued_at=int(datetime.now(UTC).timestamp()),
    )
    body = json.dumps(asdict(payload), separators=(",", ":"), sort_keys=True)
    signature = _sign_state(body, secret=settings.session_secret)
    return f"{_urlsafe_b64encode(body)}.{signature}"


def parse_oauth_state(state: str, *, settings: Settings) -> OAuthStatePayload | None:
    try:
        encoded_body, signature = state.split(".", maxsplit=1)
        body = _urlsafe_b64decode(encoded_body)
        expected_signature = _sign_state(body, secret=settings.session_secret)
        if not hmac.compare_digest(signature, expected_signature):
            return None

        payload = OAuthStatePayload(**json.loads(body))
    except (TypeError, ValueError, json.JSONDecodeError):
        return None

    issued_at = datetime.fromtimestamp(payload.issued_at, tz=UTC)
    if issued_at + timedelta(minutes=STATE_TTL_MINUTES) < datetime.now(UTC):
        return None

    return OAuthStatePayload(
        entry=sanitize_entry(payload.entry),
        redirect_to=sanitize_redirect_to(payload.redirect_to),
        frontend_origin=sanitize_frontend_origin(payload.frontend_origin),
        issued_at=payload.issued_at,
    )


def build_google_start_url(
    *,
    redirect_uri: str,
    entry: str,
    redirect_to: str,
    frontend_origin: str | None,
    settings: Settings,
) -> str:
    state = build_oauth_state(
        entry=entry,
        redirect_to=redirect_to,
        frontend_origin=frontend_origin,
        settings=settings,
    )
    return build_google_authorization_url(
        client_id=settings.google_client_id,
        redirect_uri=redirect_uri,
        state=state,
    )


@dataclass(frozen=True, slots=True)
class OAuthCallbackOutcome:
    entry: str
    redirect_to: str
    frontend_origin: str | None
    profile: GoogleOAuthProfile | None = None


async def handle_google_callback(
    *,
    code: str | None,
    state: str | None,
    redirect_uri: str,
    settings: Settings,
) -> OAuthCallbackOutcome:
    parsed_state = parse_oauth_state(state or "", settings=settings)
    if parsed_state is None or not code:
        raise GoogleOAuthError("Google sign-in could not be completed.")

    token_payload = await exchange_google_code(
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        code=code,
        redirect_uri=redirect_uri,
    )
    access_token = token_payload.get("access_token")
    if not access_token:
        raise GoogleOAuthError("Google sign-in could not be completed.")

    profile = await fetch_google_profile(access_token=access_token)
    return OAuthCallbackOutcome(
        entry=parsed_state.entry,
        redirect_to=parsed_state.redirect_to,
        frontend_origin=parsed_state.frontend_origin,
        profile=profile,
    )


async def resolve_google_user(
    user_repository: UserRepository,
    oauth_repository: OAuthAccountRepository,
    *,
    profile: GoogleOAuthProfile,
):
    created_new_user = False
    normalized_email = normalize_email(profile.email)
    existing_link = await oauth_repository.get_by_provider_subject(
        provider=GOOGLE_PROVIDER,
        provider_subject=profile.subject,
    )
    if existing_link is not None:
        user = await user_repository.get_by_id(existing_link.user_id)
        if user is None:
            raise GoogleOAuthError("Google sign-in could not be completed.")
        return GoogleUserResolution(user=user, created_new_user=False)

    user = await user_repository.get_by_email(normalized_email)
    if user is None:
        user = await user_repository.create_user(
            email=normalized_email,
            password_hash=None,
            display_name=normalize_display_name(profile.display_name),
        )
        created_new_user = True

    existing_provider_link = await oauth_repository.get_by_user_id_and_provider(
        user_id=user.id,
        provider=GOOGLE_PROVIDER,
    )
    if existing_provider_link is None:
        await oauth_repository.create_link(
            user_id=user.id,
            provider=GOOGLE_PROVIDER,
            provider_subject=profile.subject,
            email=normalized_email,
        )

    return GoogleUserResolution(user=user, created_new_user=created_new_user)


@dataclass(frozen=True, slots=True)
class GoogleUserResolution:
    user: User
    created_new_user: bool
