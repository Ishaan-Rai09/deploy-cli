from __future__ import annotations

from pydantic import BaseModel


class OAuthStartResponse(BaseModel):
    auth_url: str


class MeResponse(BaseModel):
    user_id: str
    username: str
