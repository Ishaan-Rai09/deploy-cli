from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

try:
    import keyring
except Exception:  # pragma: no cover
    keyring = None

APP_NAME = "shipfast"
TOKEN_KEY = "access_token"


@dataclass(frozen=True)
class Settings:
    api_url: str


class TokenStore:
    def save_token(self, token: str) -> None:
        if not keyring:
            raise RuntimeError("OS keyring is unavailable. Install and configure keyring backend.")
        keyring.set_password(APP_NAME, TOKEN_KEY, token)

    def load_token(self) -> Optional[str]:
        if not keyring:
            return None
        return keyring.get_password(APP_NAME, TOKEN_KEY)


def get_settings() -> Settings:
    api_url = os.getenv("SHIPFAST_API_URL", "http://localhost:8000")
    return Settings(api_url=api_url.rstrip("/"))
