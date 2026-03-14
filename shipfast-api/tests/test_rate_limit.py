import pytest

from app.middleware.rate_limit import InMemoryRateLimiter


def test_rate_limit_blocks() -> None:
    limiter = InMemoryRateLimiter(max_requests=1, per_seconds=60)
    limiter.check("k")
    with pytest.raises(Exception):
        limiter.check("k")
