from __future__ import annotations

import pytest

from kotobuddy_api.middleware.rate_limit import reset_rate_limiter


@pytest.fixture(autouse=True)
def reset_in_memory_rate_limits() -> None:
    reset_rate_limiter()
    yield
    reset_rate_limiter()
