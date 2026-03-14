from shipfast.config import Settings


def test_settings_dataclass() -> None:
    settings = Settings(api_url="http://localhost:8000")
    assert settings.api_url.startswith("http")
