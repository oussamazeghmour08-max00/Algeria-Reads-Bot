from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class DashboardStatus(StrEnum):
    NO_CHALLENGE = "no_challenge"
    POST_NOT_PUBLISHED = "post_not_published"
    AVAILABLE = "available"
    COMPLETED = "completed"


@dataclass(frozen=True, slots=True)
class ReaderSummary:
    full_name: str
    current_streak: int
    display_title: str
    level: int
    total_xp: int
    weekly_rank: int | None
    best_streak: int = 0


@dataclass(frozen=True, slots=True)
class ChallengeSummary:
    id: int
    title: str


@dataclass(frozen=True, slots=True)
class ReadingSummary:
    id: int
    title: str
    pages_from: int | None
    pages_to: int | None
    xp_reward: int


@dataclass(frozen=True, slots=True)
class DashboardSnapshot:
    reader: ReaderSummary
    status: DashboardStatus
    challenge: ChallengeSummary | None
    reading: ReadingSummary | None
    day_number: int
    total_days: int
    completed_days: int
    missing_days_count: int
    seconds_remaining: int

    @property
    def challenge_progress_percent(self) -> int:
        if self.total_days <= 0:
            return 0
        return min(max(round((self.day_number / self.total_days) * 100), 0), 100)

    @property
    def reader_progress_percent(self) -> int:
        if self.total_days <= 0:
            return 0
        return min(max(round((self.completed_days / self.total_days) * 100), 0), 100)
