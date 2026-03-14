from __future__ import annotations

from rich.console import Console

from .api_client import ApiClient

console = Console()


def print_logs(client: ApiClient, deployment_id: str) -> None:
    payload = client.get_logs(deployment_id)
    lines = payload.get("lines", [])
    if not lines:
        console.print("No logs found.")
        return
    for line in lines:
        console.print(line)
