"""Simple in-memory sliding-window rate limiter per client IP."""

from __future__ import annotations

import threading
import time
from collections import deque

from app.errors import AppError, ErrorCode


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            dq = self._hits.get(key)
            if dq is None:
                dq = deque()
                self._hits[key] = dq
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= self.max_requests:
                raise AppError(ErrorCode.RATE_LIMITED)
            dq.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()
