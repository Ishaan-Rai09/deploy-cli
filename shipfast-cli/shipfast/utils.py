from __future__ import annotations

import os
from pathlib import Path

IGNORED_DIRS = {".git", ".venv", "__pycache__", ".mypy_cache", ".pytest_cache"}
IGNORED_FILES = {".env"}


def walk_project_files(root: Path):
    for current_root, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        current_path = Path(current_root)
        for name in files:
            if name in IGNORED_FILES:
                continue
            yield current_path / name


def redact_secret(value: str) -> str:
    if len(value) <= 8:
        return "***"
    return f"{value[:4]}...{value[-4:]}"
