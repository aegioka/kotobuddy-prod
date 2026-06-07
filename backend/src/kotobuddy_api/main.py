from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from kotobuddy_api.api.errors.handlers import register_exception_handlers
from kotobuddy_api.api.v1.router import api_router
from kotobuddy_api.config.logging import configure_logging
from kotobuddy_api.config.settings import get_settings
from kotobuddy_api.middleware.rate_limit import RateLimitMiddleware
from kotobuddy_api.middleware.request_context import RequestContextMiddleware
from kotobuddy_api.middleware.security_headers import SecurityHeadersMiddleware

settings = get_settings()
configure_logging()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

app.add_middleware(RequestContextMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
