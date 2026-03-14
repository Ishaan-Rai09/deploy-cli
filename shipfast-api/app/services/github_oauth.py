from __future__ import annotations

from uuid import uuid4

USERS_BY_TOKEN = {
    "demo-token": {"id": "user_demo", "username": "demo"}
}


def start_oauth() -> dict[str, str]:
    # MVP free-tier flow: backend returns URL and user pastes token to CLI.
    return {"auth_url": "https://github.com/login/oauth/authorize?client_id=shipfast-mvp"}


def get_user_by_token(token: str) -> dict[str, str] | None:
    if token in USERS_BY_TOKEN:
        return USERS_BY_TOKEN[token]
    if token.startswith("sf_"):
        user = {"id": f"user_{uuid4().hex[:8]}", "username": "github_user"}
        USERS_BY_TOKEN[token] = user
        return user
    return None
