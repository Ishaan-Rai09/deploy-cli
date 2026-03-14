from shipfast.api_client import ApiClient
from shipfast.config import Settings


def test_api_client_headers_with_token() -> None:
    client = ApiClient(Settings(api_url="http://localhost:8000"), token="abc")
    assert client._headers["Authorization"] == "Bearer abc"
