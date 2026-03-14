from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel


class AppSettings(BaseModel):
    data_dir: Path = Path(os.getenv("SHIPFAST_DATA_DIR", ".shipfast-data"))
    database_path: Path = Path(os.getenv("SHIPFAST_DB_PATH", ".shipfast-data/shipfast.db"))
    public_base_url: str = os.getenv("SHIPFAST_PUBLIC_BASE_URL", "http://localhost")
    allowed_frameworks: tuple[str, ...] = ("fastapi", "flask")
    auth_token_ttl_seconds: int = int(os.getenv("SHIPFAST_AUTH_TOKEN_TTL_SECONDS", "86400"))
    auth_token_secret: str = os.getenv("SHIPFAST_AUTH_TOKEN_SECRET", "change-me-in-production")
    github_client_id: str = os.getenv("SHIPFAST_GITHUB_CLIENT_ID", "")
    github_client_secret: str = os.getenv("SHIPFAST_GITHUB_CLIENT_SECRET", "")
    github_oauth_scope: str = os.getenv("SHIPFAST_GITHUB_SCOPE", "read:user user:email")
    deployment_container_port: int = int(os.getenv("SHIPFAST_DEPLOY_CONTAINER_PORT", "8080"))


settings = AppSettings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
settings.database_path.parent.mkdir(parents=True, exist_ok=True)
