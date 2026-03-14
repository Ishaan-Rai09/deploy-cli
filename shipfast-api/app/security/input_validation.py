from __future__ import annotations

from fastapi import HTTPException


def validate_framework(value: str, allowed: tuple[str, ...]) -> None:
    if value not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported framework: {value}")


def validate_deployment_id(value: str) -> None:
    if not value or len(value) > 100:
        raise HTTPException(status_code=400, detail="Invalid deployment id")
