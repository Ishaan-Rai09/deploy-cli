from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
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
    def __init__(self) -> None:
        self._fallback_path = Path.home() / ".shipfast" / "config.json"

    def save_token(self, token: str) -> None:
        if keyring:
            keyring.set_password(APP_NAME, TOKEN_KEY, token)
            return
        self._fallback_path.parent.mkdir(parents=True, exist_ok=True)
        self._fallback_path.write_text(json.dumps({TOKEN_KEY: token}), encoding="utf-8")

    def load_token(self) -> Optional[str]:
        if keyring:
            return keyring.get_password(APP_NAME, TOKEN_KEY)
        if not self._fallback_path.exists():
            return None
        data = json.loads(self._fallback_path.read_text(encoding="utf-8"))
        return data.get(TOKEN_KEY)


def get_settings() -> Settings:
    api_url = os.getenv("SHIPFAST_API_URL", "http://localhost:8000")
    return Settings(api_url=api_url.rstrip("/"))
