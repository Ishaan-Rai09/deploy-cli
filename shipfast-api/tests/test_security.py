import pytest
from fastapi import HTTPException

from app.security.input_validation import validate_framework


def test_validate_framework() -> None:
    validate_framework("fastapi", ("fastapi", "flask"))


def test_validate_framework_error() -> None:
    with pytest.raises(HTTPException):
        validate_framework("django", ("fastapi", "flask"))
