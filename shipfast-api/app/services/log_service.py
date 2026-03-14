from __future__ import annotations

from app.security.secret_redaction import redact


def safe_log(lines: list[str], message: str) -> None:
    lines.append(redact(message))
