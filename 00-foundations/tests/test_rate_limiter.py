import rate_limiter
from rate_limiter import SlidingWindowRateLimiter


def test_allows_request_below_limit():
    limiter = SlidingWindowRateLimiter(
        max_requests=5,
        window_seconds=60
    )

    assert limiter.allow_request("192.168.1.10") is True

def test_blocks_request_when_limit_is_reached():
    limiter = SlidingWindowRateLimiter(
        max_requests=5,
        window_seconds=60
    )

    for _ in range(5):
        assert limiter.allow_request("192.168.1.10") is True

    assert limiter.allow_request("192.168.1.10") is False

def test_allows_request_after_old_requests_expire(monkeypatch):
    limiter = SlidingWindowRateLimiter(
        max_requests=2,
        window_seconds=60
    )

    current_time = 1000.0

    def fake_clock():
        return current_time

    monkeypatch.setattr(rate_limiter, "monotonic", fake_clock)
    assert limiter.allow_request("192.168.1.10") is True
    assert limiter.allow_request("192.168.1.10") is True
    assert limiter.allow_request("192.168.1.10") is False

    current_time = 1061.0
    assert limiter.allow_request("192.168.1.10") is True