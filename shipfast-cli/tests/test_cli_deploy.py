from pathlib import Path

from shipfast.deploy import package_project


def test_package_project(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text("print('ok')", encoding="utf-8")
    archive = package_project(tmp_path)
    assert archive.exists()
