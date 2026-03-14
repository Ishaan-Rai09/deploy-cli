from __future__ import annotations

import webbrowser

from rich.console import Console

from .api_client import ApiClient
from .config import TokenStore

console = Console()


def login_flow(client: ApiClient, token_store: TokenStore) -> None:
    payload = client.start_oauth()
    auth_url = payload.get("auth_url")
    if auth_url:
        console.print("Opening browser for GitHub OAuth login...")
        webbrowser.open(auth_url)

    token = console.input("Paste the access token from browser flow: ").strip()
    if not token:
        raise RuntimeError("No token received.")

    client.verify_token(token)
    token_store.save_token(token)
    console.print("[green]Login successful.[/green]")
