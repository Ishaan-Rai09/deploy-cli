from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import requests

from app.config import settings
from app.db.session import get_db

DEVICE_CODE_URL = "https://github.com/login/device/code"
DEVICE_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_URL = "https://api.github.com/user"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def start_device_flow() -> dict[str, str | int]:
    if not settings.github_client_id:
        raise RuntimeError("SHIPFAST_GITHUB_CLIENT_ID is not configured")

    response = requests.post(
        DEVICE_CODE_URL,
        headers={"Accept": "application/json"},
        data={"client_id": settings.github_client_id, "scope": settings.github_oauth_scope},
        timeout=20,
    )
    response.raise_for_status()
    payload = response.json()

    with get_db() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO oauth_device_sessions (
                device_code, user_code, verification_uri, verification_uri_complete,
                interval_seconds, expires_at, consumed, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                payload["device_code"],
                payload["user_code"],
                payload["verification_uri"],
                payload.get("verification_uri_complete"),
                int(payload.get("interval", 5)),
                int(datetime.now(timezone.utc).timestamp()) + int(payload["expires_in"]),
                _now_iso(),
            ),
        )

    return payload


def poll_device_flow(device_code: str) -> dict[str, str]:
    if not settings.github_client_id or not settings.github_client_secret:
        raise RuntimeError("GitHub OAuth client id/secret is not configured")

    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM oauth_device_sessions WHERE device_code = ?", (device_code,)
        ).fetchone()
    if row is None:
        raise ValueError("Unknown device_code")
    if int(row["consumed"]) == 1:
        raise ValueError("Device code already consumed")
    if int(datetime.now(timezone.utc).timestamp()) > int(row["expires_at"]):
        raise ValueError("Device code expired")

    token_response = requests.post(
        DEVICE_TOKEN_URL,
        headers={"Accept": "application/json"},
        data={
            "client_id": settings.github_client_id,
            "client_secret": settings.github_client_secret,
            "device_code": device_code,
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        },
        timeout=20,
    )
    token_response.raise_for_status()
    token_payload = token_response.json()

    if "error" in token_payload:
        raise RuntimeError(token_payload["error"])

    access_token = token_payload["access_token"]
    user_response = requests.get(
        GITHUB_USER_URL,
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {access_token}",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=20,
    )
    user_response.raise_for_status()
    user_payload = user_response.json()

    user = _upsert_user(
        github_user_id=str(user_payload["id"]),
        username=user_payload.get("login", "github-user"),
    )
    with get_db() as conn:
        conn.execute("UPDATE oauth_device_sessions SET consumed = 1 WHERE device_code = ?", (device_code,))
    return user


def _upsert_user(github_user_id: str, username: str) -> dict[str, str]:
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, username FROM users WHERE github_user_id = ?",
            (github_user_id,),
        ).fetchone()
        if row:
            if row["username"] != username:
                conn.execute("UPDATE users SET username = ? WHERE id = ?", (username, row["id"]))
            return {"id": row["id"], "username": username}

        user_id = f"usr_{uuid4().hex[:16]}"
        conn.execute(
            "INSERT INTO users (id, github_user_id, username, created_at) VALUES (?, ?, ?, ?)",
            (user_id, github_user_id, username, _now_iso()),
        )
        return {"id": user_id, "username": username}
