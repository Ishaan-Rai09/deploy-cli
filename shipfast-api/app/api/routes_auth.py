from __future__ import annotations

from fastapi import APIRouter, Depends

from app.dependencies import current_user, rate_limit_guard
from app.schemas.auth import MeResponse, OAuthStartResponse
from app.services.github_oauth import start_oauth

router = APIRouter(prefix="/v1/auth", tags=["auth"], dependencies=[Depends(rate_limit_guard)])


@router.post("/github/start", response_model=OAuthStartResponse)
def github_start() -> OAuthStartResponse:
    data = start_oauth()
    return OAuthStartResponse(auth_url=data["auth_url"])


@router.get("/me", response_model=MeResponse)
def me(user: dict[str, str] = Depends(current_user)) -> MeResponse:
    return MeResponse(user_id=user["id"], username=user["username"])
