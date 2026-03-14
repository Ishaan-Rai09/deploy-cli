from __future__ import annotations

from rich.console import Console

from .api_client import ApiClient

console = Console()


def print_status(client: ApiClient, deployment_id: str) -> None:
    payload = client.get_deployment(deployment_id)
    console.print(f"Deployment: {payload['id']}")
    console.print(f"Status: {payload['status']}")
    if payload.get("public_url"):
        console.print(f"URL: {payload['public_url']}")
