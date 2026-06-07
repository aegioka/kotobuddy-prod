from __future__ import annotations

import logging
from collections import defaultdict, deque
from dataclasses import dataclass
from time import time
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response


logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class RateLimitRule:
    max_requests: int
    window_seconds: int


RATE_LIMIT_RULES: dict[str, RateLimitRule] = {
    "auth": RateLimitRule(max_requests=8, window_seconds=60),
    "billing": RateLimitRule(max_requests=12, window_seconds=60),
    "reader_analysis": RateLimitRule(max_requests=6, window_seconds=60),
}


class InMemoryRateLimiter:
    def __init__(self) -> None:
        self._events: dict[tuple[str, str], deque[float]] = defaultdict(deque)

    def allow(self, *, bucket: str, identifier: str) -> tuple[bool, int]:
        rule = RATE_LIMIT_RULES[bucket]
        now = time()
        window_start = now - rule.window_seconds
        key = (bucket, identifier)
        bucket_events = self._events[key]

        while bucket_events and bucket_events[0] <= window_start:
            bucket_events.popleft()

        if len(bucket_events) >= rule.max_requests:
            retry_after = max(1, int(bucket_events[0] + rule.window_seconds - now))
            return False, retry_after

        bucket_events.append(now)
        return True, 0

    def reset(self) -> None:
        self._events.clear()


rate_limiter = InMemoryRateLimiter()


def reset_rate_limiter() -> None:
    rate_limiter.reset()


def resolve_rate_limit_bucket(path: str) -> str | None:
    if path.startswith("/api/v1/auth"):
        return "auth"
    if path.startswith("/api/v1/billing/webhooks/"):
        return None
    if path in {
        "/api/v1/billing/trial/start",
        "/api/v1/billing/checkout",
        "/api/v1/billing/portal",
    }:
        return "billing"
    if path == "/api/v1/reader/analyze":
        return "reader_analysis"

    return None


def resolve_client_identifier(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    if request.client and request.client.host:
        return request.client.host

    return "unknown-client"


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        bucket = resolve_rate_limit_bucket(request.url.path)
        if not bucket:
            return await call_next(request)

        identifier = resolve_client_identifier(request)
        allowed, retry_after = rate_limiter.allow(bucket=bucket, identifier=identifier)
        if allowed:
            return await call_next(request)

        request_id = getattr(request.state, "request_id", None) or request.headers.get(
            "x-request-id",
            str(uuid4()),
        )
        logger.warning(
            "rate_limit_exceeded",
            extra={
                "request_id": request_id,
                "bucket": bucket,
                "path": request.url.path,
                "client_identifier": identifier,
            },
        )

        response = JSONResponse(
            status_code=429,
            content={
                "code": "rate_limit_exceeded",
                "message": "Too many requests for this route.",
                "details": {
                    "bucket": bucket,
                    "retry_after_seconds": retry_after,
                },
            },
        )
        response.headers["Retry-After"] = str(retry_after)
        response.headers["x-request-id"] = request_id
        return response
