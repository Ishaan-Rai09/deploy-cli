from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import current_user, rate_limit_guard
from app.schemas.auth import DevicePollRequest, DevicePollResponse, DeviceStartResponse, MeResponse
from app.security.token_manager import issue_access_token
from app.services.github_oauth import poll_device_flow, start_device_flow

router = APIRouter(prefix="/v1/auth", tags=["auth"], dependencies=[Depends(rate_limit_guard)])


@router.post("/github/device/start", response_model=DeviceStartResponse)
def github_device_start() -> DeviceStartResponse:
    try:
        payload = start_device_flow()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return DeviceStartResponse(**payload)


@router.post("/github/device/poll", response_model=DevicePollResponse)
def github_device_poll(req: DevicePollRequest) -> DevicePollResponse:
    try:
        user = poll_device_flow(req.device_code)
    except RuntimeError as exc:
        msg = str(exc)
        if msg in {"authorization_pending", "slow_down"}:
            raise HTTPException(status_code=428, detail=msg) from exc
        if msg in {"expired_token", "access_denied"}:
            raise HTTPException(status_code=401, detail=msg) from exc
        raise HTTPException(status_code=500, detail=msg) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    token = issue_access_token(user_id=user["id"], username=user["username"])
    return DevicePollResponse(access_token=token)


@router.get("/me", response_model=MeResponse)
def me(user: dict[str, str | int] = Depends(current_user)) -> MeResponse:
    return MeResponse(user_id=str(user["sub"]), username=str(user["username"]))
