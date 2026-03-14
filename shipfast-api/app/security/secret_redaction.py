from __future__ import annotations

import re

TOKEN_PATTERN = re.compile(r"(token|secret|password)=([^\s]+)", re.IGNORECASE)


def redact(text: str) -> str:
    return TOKEN_PATTERN.sub(r"\1=***", text)
