from collections import defaultdict, deque
from dataclasses import dataclass
import math
import threading
import time
from typing import Callable, Deque, Dict, Optional

from dotenv import load_dotenv

from src.services.config import read_positive_int

load_dotenv()


@dataclass(frozen=True)
class RateLimitStatus:
    """Result of a rate-limit check or status query."""

    allowed: bool
    limit: int
    remaining: int
    reset_after_seconds: int
    retry_after_seconds: int = 0

    def to_headers(self) -> Dict[str, str]:
        headers = {
            "X-RateLimit-Limit": str(self.limit),
            "X-RateLimit-Remaining": str(self.remaining),
            "X-RateLimit-Reset": str(self.reset_after_seconds),
        }
        if not self.allowed and self.retry_after_seconds > 0:
            headers["Retry-After"] = str(self.retry_after_seconds)
        return headers


class SlidingWindowRateLimiter:
    """Thread-safe sliding-window rate limiter keyed by API key."""

    def __init__(
        self,
        tier_limits: Optional[Dict[str, int]] = None,
        window_seconds: Optional[int] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        free_limit = read_positive_int("RATE_LIMIT_REQUESTS", 5)
        pro_limit = read_positive_int("PRO_RATE_LIMIT_REQUESTS", 20)
        self._tier_limits: Dict[str, int] = dict(
            tier_limits if tier_limits is not None else {"free": free_limit, "pro": pro_limit}
        )
        self._default_limit = self._tier_limits.get("free", free_limit)
        self._window_seconds = (
            window_seconds
            if window_seconds is not None and window_seconds > 0
            else read_positive_int("RATE_LIMIT_WINDOW_SECONDS", 60)
        )
        self._clock = clock
        self._requests: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    @property
    def window_seconds(self) -> int:
        return self._window_seconds

    def _limit_for_tier(self, tier: str) -> int:
        return self._tier_limits.get(tier, self._default_limit)

    def _prune(self, timestamps: Deque[float], now: float) -> None:
        cutoff = now - self._window_seconds
        while timestamps and timestamps[0] <= cutoff:
            timestamps.popleft()

    def _reset_after(self, timestamps: Deque[float], now: float) -> int:
        if not timestamps:
            return 0
        elapsed = now - timestamps[0]
        remaining = max(0.0, self._window_seconds - elapsed)
        return max(1, math.ceil(remaining)) if remaining > 0 else 0

    def check_and_record(self, api_key: str, tier: str = "free") -> RateLimitStatus:
        """Check whether a request is allowed and record it if so."""
        limit = self._limit_for_tier(tier)
        with self._lock:
            now = self._clock()
            timestamps = self._requests[api_key]
            self._prune(timestamps, now)

            if len(timestamps) >= limit:
                retry_after = self._reset_after(timestamps, now) or 1
                return RateLimitStatus(
                    allowed=False,
                    limit=limit,
                    remaining=0,
                    reset_after_seconds=retry_after,
                    retry_after_seconds=retry_after,
                )

            timestamps.append(now)
            remaining = max(0, limit - len(timestamps))
            reset_after = self._reset_after(timestamps, now)
            return RateLimitStatus(
                allowed=True,
                limit=limit,
                remaining=remaining,
                reset_after_seconds=reset_after,
            )

    def get_status(self, api_key: str, tier: str = "free") -> RateLimitStatus:
        """Return current rate-limit status without recording a request."""
        limit = self._limit_for_tier(tier)
        with self._lock:
            now = self._clock()
            timestamps = self._requests[api_key]
            self._prune(timestamps, now)
            remaining = max(0, limit - len(timestamps))
            reset_after = self._reset_after(timestamps, now)
            return RateLimitStatus(
                allowed=remaining > 0,
                limit=limit,
                remaining=remaining,
                reset_after_seconds=reset_after,
                retry_after_seconds=0 if remaining > 0 else (reset_after or 1),
            )


rate_limiter = SlidingWindowRateLimiter()


def get_rate_limiter() -> SlidingWindowRateLimiter:
    """FastAPI dependency returning the active SlidingWindowRateLimiter."""
    return rate_limiter
