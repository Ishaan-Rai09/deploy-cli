from __future__ import annotations

import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path
from socket import socket
from uuid import uuid4

from app.config import settings
from app.db.session import get_db
from app.security.secret_redaction import redact
from app.services.pipeline_service import extract_archive


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _reserve_port() -> int:
    with socket() as s:
        s.bind(("", 0))
        return int(s.getsockname()[1])


def create_deployment(owner_id: str, framework: str, dependency_file: str, archive_path: Path) -> dict[str, str | int | None]:
    deployment_id = f"dep_{uuid4().hex[:20]}"
    workdir = settings.data_dir / "deployments" / deployment_id
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO deployments (
                id, owner_id, framework, dependency_file, status, public_url,
                image_tag, container_name, host_port, workdir, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                deployment_id,
                owner_id,
                framework,
                dependency_file,
                "queued",
                None,
                None,
                None,
                None,
                str(workdir),
                _now_iso(),
                _now_iso(),
            ),
        )

    thread = threading.Thread(
        target=_run_deployment,
        args=(deployment_id, archive_path),
        daemon=True,
    )
    thread.start()
    return get_deployment(deployment_id)


def get_deployment(deployment_id: str) -> dict[str, str | int | None] | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM deployments WHERE id = ?", (deployment_id,)).fetchone()
    if row is None:
        return None
    return dict(row)


def get_logs(deployment_id: str) -> list[str]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT line FROM deployment_logs WHERE deployment_id = ? ORDER BY id ASC", (deployment_id,)
        ).fetchall()
    return [r["line"] for r in rows]


def _append_log(deployment_id: str, line: str) -> None:
    safe_line = redact(line)
    with get_db() as conn:
        conn.execute(
            "INSERT INTO deployment_logs (deployment_id, line, created_at) VALUES (?, ?, ?)",
            (deployment_id, safe_line, _now_iso()),
        )


def _set_status(
    deployment_id: str,
    status: str,
    public_url: str | None = None,
    image_tag: str | None = None,
    container_name: str | None = None,
    host_port: int | None = None,
) -> None:
    with get_db() as conn:
        conn.execute(
            """
            UPDATE deployments
            SET status = ?, public_url = COALESCE(?, public_url),
                image_tag = COALESCE(?, image_tag),
                container_name = COALESCE(?, container_name),
                host_port = COALESCE(?, host_port),
                updated_at = ?
            WHERE id = ?
            """,
            (status, public_url, image_tag, container_name, host_port, _now_iso(), deployment_id),
        )


def _run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, check=False)


def _run_deployment(deployment_id: str, archive_path: Path) -> None:
    record = get_deployment(deployment_id)
    if not record:
        return

    framework = str(record["framework"])
    workdir = Path(str(record["workdir"]))
    source_dir = workdir / "src"
    image_tag = f"shipfast-{deployment_id}"
    container_name = f"shipfast-{deployment_id}"
    host_port = _reserve_port()

    _set_status(deployment_id, "building")
    _append_log(deployment_id, "Starting deployment")

    try:
        source_dir.mkdir(parents=True, exist_ok=True)
        _append_log(deployment_id, "Extracting project archive")
        extract_archive(archive_path, source_dir)

        # Ensure old container/image does not conflict with a reused deployment id.
        _run(["docker", "rm", "-f", container_name])

        dockerfile = _build_dockerfile(source_dir, framework)
        _append_log(deployment_id, "Building Docker image")
        build_cmd = ["docker", "build", "-t", image_tag, "-f", str(dockerfile), str(source_dir)]
        build_result = _run(build_cmd)
        if build_result.stdout:
            _append_log(deployment_id, build_result.stdout.strip())
        if build_result.returncode != 0:
            if build_result.stderr:
                _append_log(deployment_id, build_result.stderr.strip())
            raise RuntimeError("Docker build failed")

        _append_log(deployment_id, "Starting container")
        run_cmd = [
            "docker",
            "run",
            "-d",
            "--name",
            container_name,
            "-p",
            f"{host_port}:{settings.deployment_container_port}",
            image_tag,
        ]
        run_result = _run(run_cmd)
        if run_result.returncode != 0:
            if run_result.stderr:
                _append_log(deployment_id, run_result.stderr.strip())
            raise RuntimeError("Docker run failed")

        public_url = f"http://localhost:{host_port}"
        _set_status(
            deployment_id,
            "ready",
            public_url=public_url,
            image_tag=image_tag,
            container_name=container_name,
            host_port=host_port,
        )
        _append_log(deployment_id, f"Deployment ready at {public_url}")
    except Exception as exc:
        _append_log(deployment_id, f"Deployment failed: {exc}")
        _set_status(deployment_id, "failed")


def _build_dockerfile(source_dir: Path, framework: str) -> Path:
    dockerfile = source_dir / "Dockerfile.shipfast"
    if framework == "fastapi":
        command = 'CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]'
    else:
        command = 'CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:8080"]'

    dockerfile.write_text(
        "\n".join(
            [
                "FROM python:3.11-slim",
                "WORKDIR /app",
                "COPY . .",
                "RUN pip install --no-cache-dir -r requirements.txt || pip install --no-cache-dir .",
                "EXPOSE 8080",
                command,
                "",
            ]
        ),
        encoding="utf-8",
    )
    return dockerfile
