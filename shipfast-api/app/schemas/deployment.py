from __future__ import annotations

from pydantic import BaseModel


class DeploymentResponse(BaseModel):
    id: str
    status: str
    public_url: str | None = None


class DeploymentLogsResponse(BaseModel):
    id: str
    lines: list[str]
