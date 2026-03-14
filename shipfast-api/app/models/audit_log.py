from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AuditLog:
    action: str
    actor: str
    subject: str
    metadata: dict[str, str]
