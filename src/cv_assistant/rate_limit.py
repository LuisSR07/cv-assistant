"""Limits how many questions each visitor can ask, to protect the API budget."""

import threading
import time
from collections import deque
from typing import Callable


class RateLimiter:
    """Sliding-window limiter kept in memory.

    Each serverless instance has its own memory, so this is a first line of defence,
    not an exact global count. The hard guarantee is the spend limit set in the
    Anthropic Console.
    """

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._clock = clock
        self._requests: dict[str, deque[float]] = {}
        # FastAPI runs requests in parallel threads. Without the lock, two requests from the
        # same visitor could both read "1 left" at the same moment and both get through.
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        with self._lock:
            now = self._clock()
            self._forget_expired(now)

            timestamps = self._requests.setdefault(key, deque())
            if len(timestamps) >= self._max_requests:
                return False

            timestamps.append(now)
            return True

    def tracked_visitors(self) -> int:
        with self._lock:
            return len(self._requests)

    def _forget_expired(self, now: float) -> None:
        """Drop old timestamps, and visitors with none left, so memory does not grow forever."""
        # list() takes a copy of the keys: deleting from a dict while looping over it fails.
        for key in list(self._requests):  # NOSONAR
            timestamps = self._requests[key]
            while timestamps and now - timestamps[0] >= self._window_seconds:
                timestamps.popleft()
            if not timestamps:
                del self._requests[key]
