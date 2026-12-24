
from collections import defaultdict, deque
from threading import Lock
from time import monotonic


class SlidingWindowRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        if max_requests <= 0 or window_seconds <= 0:
            raise ValueError("Rate-limit settings must be positive")

        self.max_requests = max_requests
        self.window_seconds = window_seconds

        self.requests = defaultdict(deque)
        self.lock = Lock()

    def allow_request(self, key: str) -> bool:
        now = monotonic()
        window_start = now - self.window_seconds

        with self.lock:
            timestamps = self.requests[key]

            # Remove requests outside the current time window.
            while timestamps and timestamps[0] <= window_start:
                timestamps.popleft()

            # Reject the request if the limit has been reached.
            if len(timestamps) >= self.max_requests:
                return False

            # Record this request.
            timestamps.append(now)

            return True
