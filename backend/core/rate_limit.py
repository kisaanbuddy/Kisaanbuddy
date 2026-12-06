"""Shared SlowAPI rate-limiter configuration and webhook exemption helpers."""
from __future__ import annotations

from typing import Callable, TypeVar

from core.config import settings

F = TypeVar("F", bound=Callable)

try:
    from slowapi import Limiter, _rate_limit_exceeded_handler
    from slowapi.errors import RateLimitExceeded
    from slowapi.middleware import SlowAPIMiddleware
    from slowapi.util import get_remote_address

    _HAS_SLOWAPI = True
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"],
    )
except ImportError:  # pragma: no cover
    _HAS_SLOWAPI = False
    limiter = None
    RateLimitExceeded = None
    SlowAPIMiddleware = None
    _rate_limit_exceeded_handler = None


def exempt_rate_limit(func: F) -> F:
    """Exempt an endpoint from global SlowAPI rate limits when slowapi is installed."""
    if _HAS_SLOWAPI and limiter is not None:
        return limiter.exempt(func)  # type: ignore[return-value]
    return func
