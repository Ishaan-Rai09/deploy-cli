from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel


class AppSettings(BaseModel):
    data_dir: Path = Path(".shipfast-data")
    public_base_url: str = "https://shipfast.app"
    allowed_frameworks: tuple[str, ...] = ("fastapi", "flask")


settings = AppSettings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
