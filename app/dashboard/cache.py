from __future__ import annotations

from dataclasses import dataclass
from time import monotonic

from app.dashboard.models import DashboardSnapshot


@dataclass(slots=True)
class _CacheEntry:
    snapshot: DashboardSnapshot
    expires_at: float


class DashboardCache:
    """Small in-process TTL cache for dashboard snapshots.

    The cache is intentionally short-lived and can be explicitly invalidated
    after state-changing actions such as completing a reading.
    """

    def __init__(self, ttl_seconds: float = 8.0) -> None:
        self.ttl_seconds = max(float(ttl_seconds), 0.0)
        self._entries: dict[int, _CacheEntry] = {}

    def get(self, telegram_id: int) -> DashboardSnapshot | None:
        entry = self._entries.get(telegram_id)
        if entry is None:
            return None
        if monotonic() >= entry.expires_at:
            self._entries.pop(telegram_id, None)
            return None
        return entry.snapshot

    def set(self, telegram_id: int, snapshot: DashboardSnapshot) -> None:
        if self.ttl_seconds <= 0:
            return
        self._entries[telegram_id] = _CacheEntry(
            snapshot=snapshot,
            expires_at=monotonic() + self.ttl_seconds,
        )

    def invalidate(self, telegram_id: int) -> None:
        self._entries.pop(telegram_id, None)

    def clear(self) -> None:
        self._entries.clear()


dashboard_cache = DashboardCache()

__all__ = ["DashboardCache", "dashboard_cache"]
