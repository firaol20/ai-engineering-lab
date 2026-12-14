from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import threading
from typing import Callable, Dict, Optional, Tuple

from dotenv import load_dotenv

from src.services.config import read_positive_int

load_dotenv()


def _utc_today() -> date:
    return datetime.now(timezone.utc).date()


@dataclass(frozen=True)
class QuotaStatus:
    """Represents daily usage quota status for an API key."""

    allowed: bool
    tier: str
    limit: int
    used: int
    remaining: int
    reset_date: str

    def to_headers(self) -> Dict[str, str]:
        return {
            "X-Quota-Limit": str(self.limit),
            "X-Quota-Remaining": str(self.remaining),
            "X-Quota-Reset": self.reset_date,
        }


class QuotaTracker:
    """Thread-safe daily usage quota tracker keyed by API key."""

    def __init__(
        self,
        tier_quotas: Optional[Dict[str, int]] = None,
        date_provider: Callable[[], date] = _utc_today,
    ) -> None:
        free_quota = read_positive_int("FREE_DAILY_QUOTA", 20)
        pro_quota = read_positive_int("PRO_DAILY_QUOTA", 200)
        self._tier_quotas: Dict[str, int] = dict(
            tier_quotas if tier_quotas is not None else {"free": free_quota, "pro": pro_quota}
        )
        self._default_quota = self._tier_quotas.get("free", free_quota)
        self._date_provider = date_provider
        self._usage: Dict[str, Tuple[date, int]] = {}
        self._lock = threading.Lock()

    def _limit_for_tier(self, tier: str) -> int:
        return self._tier_quotas.get(tier, self._default_quota)

    def _current_used(self, api_key: str, today: date) -> int:
        record = self._usage.get(api_key)
        if record is None or record[0] != today:
            return 0
        return record[1]

    def _build_status(self, tier: str, limit: int, used: int, today: date, allowed: bool) -> QuotaStatus:
        next_reset = (today + timedelta(days=1)).isoformat()
        return QuotaStatus(
            allowed=allowed,
            tier=tier,
            limit=limit,
            used=used,
            remaining=max(0, limit - used),
            reset_date=next_reset,
        )

    def get_status(self, api_key: str, tier: str = "free") -> QuotaStatus:
        """Return current quota status without consuming a unit."""
        limit = self._limit_for_tier(tier)
        with self._lock:
            today = self._date_provider()
            used = self._current_used(api_key, today)
            return self._build_status(tier, limit, used, today, allowed=used < limit)

    def consume(self, api_key: str, tier: str = "free") -> QuotaStatus:
        """Consume one unit of daily quota if available."""
        limit = self._limit_for_tier(tier)
        with self._lock:
            today = self._date_provider()
            used = self._current_used(api_key, today)
            if used >= limit:
                return self._build_status(tier, limit, used, today, allowed=False)

            new_used = used + 1
            self._usage[api_key] = (today, new_used)
            return self._build_status(tier, limit, new_used, today, allowed=True)


quota_tracker = QuotaTracker()


def get_quota_tracker() -> QuotaTracker:
    """FastAPI dependency returning the active QuotaTracker."""
    return quota_tracker
