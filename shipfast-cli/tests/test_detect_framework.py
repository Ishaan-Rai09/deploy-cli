from pathlib import Path

import pytest

from shipfast.detect_framework import FrameworkDetectionError, detect_framework


def test_detect_fastapi(tmp_path: Path) -> None:
    file = tmp_path / "main.py"
    file.write_text("from fastapi import FastAPI\napp = FastAPI()", encoding="utf-8")
    assert detect_framework(tmp_path) == "fastapi"


def test_detect_flask(tmp_path: Path) -> None:
    file = tmp_path / "app.py"
    file.write_text("from flask import Flask\napp = Flask(__name__)", encoding="utf-8")
    assert detect_framework(tmp_path) == "flask"


def test_detect_framework_fail(tmp_path: Path) -> None:
    file = tmp_path / "a.py"
    file.write_text("print('hello')", encoding="utf-8")
    with pytest.raises(FrameworkDetectionError):
        detect_framework(tmp_path)
