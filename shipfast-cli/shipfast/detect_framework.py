from __future__ import annotations

from pathlib import Path

from .utils import walk_project_files

FASTAPI_MARKER = "from fastapi import FastAPI"
FLASK_MARKER = "from flask import Flask"


class FrameworkDetectionError(RuntimeError):
    pass


def detect_framework(project_dir: Path) -> str:
    for file_path in walk_project_files(project_dir):
        if file_path.suffix != ".py":
            continue
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        if FASTAPI_MARKER in content:
            return "fastapi"
        if FLASK_MARKER in content:
            return "flask"
    raise FrameworkDetectionError(
        "Could not detect Python framework. Supported frameworks: FastAPI, Flask."
    )


def detect_dependency_file(project_dir: Path) -> Path:
    req = project_dir / "requirements.txt"
    pyproject = project_dir / "pyproject.toml"
    if req.exists():
        return req
    if pyproject.exists():
        return pyproject
    raise FileNotFoundError("No requirements.txt or pyproject.toml found.")
