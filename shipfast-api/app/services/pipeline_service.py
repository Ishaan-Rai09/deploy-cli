from __future__ import annotations

import shutil
import tarfile
from pathlib import Path


def extract_archive(archive_path: Path, target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive.getmembers():
            member_path = target_dir / member.name
            resolved = member_path.resolve()
            if not str(resolved).startswith(str(target_dir.resolve())):
                raise ValueError("Archive contains unsafe path traversal entry")
        archive.extractall(target_dir)


def cleanup_directory(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
