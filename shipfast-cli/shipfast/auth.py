from __future__ import annotations

import time
import webbrowser

from rich.console import Console

from .api_client import ApiClient
from .config import TokenStore

console = Console()


def login_flow(client: ApiClient, token_store: TokenStore) -> None:
    payload = client.start_oauth()
    auth_url = payload.get("verification_uri_complete") or payload.get("verification_uri")
    if auth_url:
        console.print("Opening browser for GitHub OAuth login...")
        webbrowser.open(auth_url)

    device_code = payload.get("device_code")
    if not device_code:
        raise RuntimeError("No device_code returned from auth server.")

    user_code = payload.get("user_code")
    if user_code:
        console.print(f"If prompted, enter code: [bold]{user_code}[/bold]")

    interval = int(payload.get("interval", 5))
    expires_in = int(payload.get("expires_in", 900))
    deadline = time.time() + expires_in

    token = ""
    while time.time() < deadline:
        poll_payload = client.poll_oauth(device_code=device_code)
        if poll_payload.get("pending"):
            time.sleep(interval)
            continue
        token = str(poll_payload.get("access_token", ""))
        if token:
            break
        time.sleep(interval)

    if not token:
        raise RuntimeError("OAuth login timed out before token was issued.")

    client.verify_token(token)
    token_store.save_token(token)
    console.print("[green]Login successful.[/green]")
