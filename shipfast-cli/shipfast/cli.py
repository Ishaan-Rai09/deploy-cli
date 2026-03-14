from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from .api_client import ApiClient
from .auth import login_flow
from .config import TokenStore, get_settings
from .deploy import deploy_project
from .logs import print_logs
from .status import print_status

app = typer.Typer(help="ShipFast deploys FastAPI and Flask apps in one command.")
console = Console()


def _authenticated_client() -> ApiClient:
    settings = get_settings()
    token = TokenStore().load_token()
    if not token:
        raise typer.BadParameter("Not logged in. Run: shipfast login")
    return ApiClient(settings=settings, token=token)


@app.command()
def login() -> None:
    """Authenticate with GitHub OAuth via ShipFast backend."""
    settings = get_settings()
    client = ApiClient(settings=settings)
    login_flow(client=client, token_store=TokenStore())


@app.command()
def deploy(project_dir: Path = Path.cwd()) -> None:
    """Deploy the current Python project."""
    if not project_dir.exists() or not project_dir.is_dir():
        raise typer.BadParameter("Invalid project directory.")

    client = _authenticated_client()
    try:
        url = deploy_project(client=client, project_dir=project_dir)
    except Exception as exc:
        console.print(f"[red]Deployment failed:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    console.print("\n[green]Your app is live:[/green]")
    console.print(f"[bold]{url}[/bold]")


@app.command()
def logs(deployment_id: str) -> None:
    """Show deployment logs."""
    client = _authenticated_client()
    print_logs(client=client, deployment_id=deployment_id)


@app.command()
def status(deployment_id: str) -> None:
    """Show deployment status."""
    client = _authenticated_client()
    print_status(client=client, deployment_id=deployment_id)


if __name__ == "__main__":
    app()
