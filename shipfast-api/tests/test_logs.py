from app.security.secret_redaction import redact


def test_secret_redaction() -> None:
    assert "***" in redact("token=my-secret-value")
