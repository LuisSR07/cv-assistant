"""Limits how many questions each visitor can ask, to protect the API budget."""

import time
from collections import defaultdict, deque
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
        self._requests: defaultdict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = self._clock()
        timestamps = self._requests[key]

        # Forget requests that are older than the window.
        while timestamps and now - timestamps[0] >= self._window_seconds:
            timestamps.popleft()

        if len(timestamps) >= self._max_requests:
            return False

        timestamps.append(now)
        return True
