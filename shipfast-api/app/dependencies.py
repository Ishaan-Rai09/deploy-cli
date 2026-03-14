from __future__ import annotations

from fastapi import Depends, Request

from app.middleware.rate_limit import rate_limiter
from app.security.token_manager import get_bearer_token, require_user


def rate_limit_guard(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    rate_limiter.check(client_ip)


def current_user(token: str = Depends(get_bearer_token)) -> dict[str, str]:
    return require_user(token)
