from __future__ import annotations

import shutil

from fastapi import APIRouter

from app.config import settings

router = APIRouter(prefix="/v1/status", tags=["status"])


@router.get("/health")
def health() -> dict[str, str]:
    docker_ok = "yes" if shutil.which("docker") else "no"
    db_ok = "yes" if settings.database_path.exists() else "no"
    return {"status": "ok", "docker": docker_ok, "database": db_ok}
