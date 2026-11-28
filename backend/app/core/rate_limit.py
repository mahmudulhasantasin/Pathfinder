from collections import defaultdict, deque
from threading import Lock
import time
from typing import Deque, Dict

from fastapi import HTTPException, Request, status

from app.core.config import get_settings


class SlidingWindowRateLimiter:
    """Thread-safe in-memory rate limiter for local/MVP protection."""

    def __init__(self) -> None:
        self._buckets: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        settings = get_settings()
        if not settings.RATE_LIMIT_ENABLED:
            return

        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._buckets[key]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please wait a moment and try again.",
                )
            q.append(now)


rate_limiter = SlidingWindowRateLimiter()


def limit_by_ip(scope: str, max_requests: int = 30, window_seconds: int = 60):
    def _dep(request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        rate_limiter.check(f"{scope}:{client_host}", max_requests, window_seconds)

    return _dep
