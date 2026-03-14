from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.config import settings
from app.dependencies import current_user, rate_limit_guard
from app.schemas.deployment import DeploymentResponse
from app.security.input_validation import validate_deployment_id, validate_framework
from app.services.deployment_service import create_deployment, get_deployment

router = APIRouter(
    prefix="/v1/deployments",
    tags=["deployments"],
    dependencies=[Depends(rate_limit_guard)],
)


@router.post("", response_model=DeploymentResponse)
async def create(
    archive: UploadFile = File(...),
    framework: str = Form(...),
    dependency_file: str = Form(...),
    user: dict[str, str | int] = Depends(current_user),
) -> DeploymentResponse:
    validate_framework(framework, settings.allowed_frameworks)

    target_dir = settings.data_dir / "uploads"
    target_dir.mkdir(parents=True, exist_ok=True)
    archive_path = target_dir / archive.filename
    content = await archive.read()
    archive_path.write_bytes(content)

    deployment = create_deployment(
        owner_id=str(user["sub"]), framework=framework, dependency_file=dependency_file, archive_path=archive_path
    )
    return DeploymentResponse(
        id=str(deployment["id"]),
        status=str(deployment["status"]),
        public_url=deployment["public_url"],
    )


@router.get("/{deployment_id}", response_model=DeploymentResponse)
def get(deployment_id: str, user: dict[str, str | int] = Depends(current_user)) -> DeploymentResponse:
    validate_deployment_id(deployment_id)
    deployment = get_deployment(deployment_id)
    if not deployment or str(deployment["owner_id"]) != str(user["sub"]):
        raise HTTPException(status_code=404, detail="Deployment not found")
    return DeploymentResponse(
        id=str(deployment["id"]),
        status=str(deployment["status"]),
        public_url=deployment["public_url"],
    )
