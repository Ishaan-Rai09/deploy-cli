from __future__ import annotations

import threading
import time
from pathlib import Path
from uuid import uuid4

from app.config import settings
from app.models.deployment import Deployment
from app.security.dependency_scan import scan_dependency_file
from app.services.container_service import build_container
from app.services.log_service import safe_log
from app.services.pipeline_service import extract_archive

DEPLOYMENTS: dict[str, Deployment] = {}


def create_deployment(owner_id: str, framework: str, dependency_file: str, archive_path: Path) -> Deployment:
    deployment = Deployment(
        id=uuid4().hex,
        owner_id=owner_id,
        framework=framework,
        dependency_file=dependency_file,
    )
    DEPLOYMENTS[deployment.id] = deployment
    thread = threading.Thread(
        target=_run_deployment,
        args=(deployment.id, archive_path),
        daemon=True,
    )
    thread.start()
    return deployment


def get_deployment(deployment_id: str) -> Deployment | None:
    return DEPLOYMENTS.get(deployment_id)


def get_logs(deployment_id: str) -> list[str]:
    deployment = DEPLOYMENTS.get(deployment_id)
    if not deployment:
        return []
    return deployment.logs


def _run_deployment(deployment_id: str, archive_path: Path) -> None:
    deployment = DEPLOYMENTS[deployment_id]
    deployment.status = "building"
    workdir = settings.data_dir / deployment_id / "src"

    safe_log(deployment.logs, "Starting deployment pipeline")
    safe_log(deployment.logs, "Extracting project archive")
    extract_archive(archive_path=archive_path, target_dir=workdir)
    time.sleep(1)

    safe_log(deployment.logs, f"Building {build_container(deployment.framework)}")
    time.sleep(1)

    for finding in scan_dependency_file(deployment.dependency_file):
        safe_log(deployment.logs, finding)

    server = "uvicorn" if deployment.framework == "fastapi" else "gunicorn"
    safe_log(deployment.logs, f"Starting app server with {server}")
    time.sleep(1)

    deployment.status = "ready"
    deployment.public_url = f"https://{deployment.id[:8]}.shipfast.app"
    safe_log(deployment.logs, f"Deployment finished at {deployment.public_url}")
