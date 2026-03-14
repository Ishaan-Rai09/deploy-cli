from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import current_user, rate_limit_guard
from app.schemas.deployment import DeploymentLogsResponse
from app.security.input_validation import validate_deployment_id
from app.services.deployment_service import get_deployment, get_logs

router = APIRouter(
    prefix="/v1/deployments",
    tags=["logs"],
    dependencies=[Depends(rate_limit_guard)],
)


@router.get("/{deployment_id}/logs", response_model=DeploymentLogsResponse)
def logs(deployment_id: str, user: dict[str, str | int] = Depends(current_user)) -> DeploymentLogsResponse:
    validate_deployment_id(deployment_id)
    deployment = get_deployment(deployment_id)
    if not deployment or str(deployment["owner_id"]) != str(user["sub"]):
        raise HTTPException(status_code=404, detail="Deployment not found")
    return DeploymentLogsResponse(id=deployment_id, lines=get_logs(deployment_id))
