from __future__ import annotations

import tarfile
import tempfile
import time
from pathlib import Path

from rich.console import Console

from .api_client import ApiClient
from .detect_framework import detect_dependency_file, detect_framework
from .utils import walk_project_files

console = Console()


def package_project(project_dir: Path) -> Path:
    temp_dir = Path(tempfile.mkdtemp(prefix="shipfast-"))
    archive_path = temp_dir / "project.tar.gz"
    with tarfile.open(archive_path, "w:gz") as archive:
        for file_path in walk_project_files(project_dir):
            archive.add(file_path, arcname=file_path.relative_to(project_dir))
    return archive_path


def deploy_project(client: ApiClient, project_dir: Path) -> str:
    console.print("[cyan]Detecting project type...[/cyan]")
    framework = detect_framework(project_dir)

    console.print("[cyan]Detecting dependencies...[/cyan]")
    dependency_file = detect_dependency_file(project_dir)

    console.print("[cyan]Preparing deployment package...[/cyan]")
    archive_path = package_project(project_dir)

    console.print("[cyan]Uploading and deploying...[/cyan]")
    deployment = client.create_deployment(
        archive_path=archive_path,
        framework=framework,
        dependency_file=dependency_file.name,
    )
    deployment_id = deployment["id"]

    last_log_index = 0
    while True:
        status = client.get_deployment(deployment_id)
        logs = client.get_logs(deployment_id).get("lines", [])
        for line in logs[last_log_index:]:
            console.print(f"[dim]{line}[/dim]")
        last_log_index = len(logs)

        state = status.get("status", "unknown")
        if state in {"failed", "ready"}:
            if state == "failed":
                raise RuntimeError("Deployment failed. Run shipfast logs for details.")
            return status["public_url"]
        time.sleep(2)
