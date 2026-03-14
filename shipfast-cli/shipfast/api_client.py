from __future__ import annotations

from pathlib import Path
from typing import Any

import requests

from .config import Settings


class ApiClient:
    def __init__(self, settings: Settings, token: str | None = None) -> None:
        self.settings = settings
        self._token = token

    @property
    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def start_oauth(self) -> dict[str, Any]:
        response = requests.post(
            f"{self.settings.api_url}/v1/auth/github/device/start", headers=self._headers, timeout=15
        )
        response.raise_for_status()
        return response.json()

    def poll_oauth(self, device_code: str) -> dict[str, Any]:
        response = requests.post(
            f"{self.settings.api_url}/v1/auth/github/device/poll",
            headers=self._headers,
            json={"device_code": device_code},
            timeout=20,
        )
        if response.status_code == 428:
            return {"pending": True, "detail": response.json().get("detail", "authorization_pending")}
        response.raise_for_status()
        return response.json()

    def verify_token(self, token: str) -> dict[str, Any]:
        response = requests.get(
            f"{self.settings.api_url}/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=15,
        )
        response.raise_for_status()
        return response.json()

    def create_deployment(
        self, archive_path: Path, framework: str, dependency_file: str
    ) -> dict[str, Any]:
        with archive_path.open("rb") as archive:
            files = {"archive": (archive_path.name, archive, "application/gzip")}
            data = {"framework": framework, "dependency_file": dependency_file}
            response = requests.post(
                f"{self.settings.api_url}/v1/deployments",
                headers=self._headers,
                data=data,
                files=files,
                timeout=120,
            )
        response.raise_for_status()
        return response.json()

    def get_deployment(self, deployment_id: str) -> dict[str, Any]:
        response = requests.get(
            f"{self.settings.api_url}/v1/deployments/{deployment_id}",
            headers=self._headers,
            timeout=20,
        )
        response.raise_for_status()
        return response.json()

    def get_logs(self, deployment_id: str) -> dict[str, Any]:
        response = requests.get(
            f"{self.settings.api_url}/v1/deployments/{deployment_id}/logs",
            headers=self._headers,
            timeout=20,
        )
        response.raise_for_status()
        return response.json()
