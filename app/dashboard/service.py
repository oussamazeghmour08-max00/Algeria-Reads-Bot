from __future__ import annotations

from datetime import date
import logging
from time import perf_counter

from sqlalchemy.ext.asyncio import AsyncSession

from app.dashboard.cache import dashboard_cache
from app.dashboard.models import (
    ChallengeSummary,
    DashboardSnapshot,
    DashboardStatus,
    ReaderSummary,
    ReadingSummary,
)
from app.services.challenge_service import ChallengeService
from app.services.daily_post_service import DailyPostService
from app.services.profile_service import ProfileService
from app.services.reading_log_service import ReadingLogService
from app.ui.text import normalize_display_name
from app.utils.time import challenge_day_number, get_today, seconds_until_next_reading_day

logger = logging.getLogger(__name__)


class DashboardService:
    """Build a complete read-only dashboard snapshot.

    The returned model is detached from SQLAlchemy entities so presentation code
    never depends on an open database session.
    """

    def __init__(self, session: AsyncSession) -> None:
        self.challenge_service = ChallengeService(session)
        self.daily_post_service = DailyPostService(session)
        self.reading_service = ReadingLogService(session)
        self.profile_service = ProfileService(session)

    async def build(
        self,
        *,
        telegram_id: int,
        current_date: date | None = None,
    ) -> DashboardSnapshot:
        started_at = perf_counter()
        today = current_date or get_today()
        profile = await self.profile_service.get_profile(telegram_id, today)
        reader = ReaderSummary(
            full_name=normalize_display_name(
                profile.user.full_name or profile.user.username,
                fallback="قارئ",
            ),
            current_streak=max(int(profile.user.current_streak or 0), 0),
            display_title=profile.progress.display_title,
            level=max(int(profile.progress.level), 1),
            total_xp=max(int(profile.progress.total_xp), 0),
            weekly_rank=profile.weekly_rank,
            best_streak=max(int(profile.user.best_streak or 0), 0),
        )
        challenge = await self.challenge_service.get_current_challenge(today)
        seconds_remaining = seconds_until_next_reading_day()

        if challenge is None:
            snapshot = DashboardSnapshot(
                reader=reader,
                status=DashboardStatus.NO_CHALLENGE,
                challenge=None,
                reading=None,
                day_number=0,
                total_days=0,
                completed_days=0,
                missing_days_count=0,
                seconds_remaining=seconds_remaining,
            )
            logger.debug(
                "Dashboard snapshot built in %.2f ms (telegram_id=%s, status=%s)",
                (perf_counter() - started_at) * 1000,
                telegram_id,
                snapshot.status,
            )
            return snapshot

        total_days = max((challenge.end_date - challenge.start_date).days + 1, 1)
        day_number = min(max(challenge_day_number(challenge.start_date, today), 1), total_days)
        post = await self.daily_post_service.get_post_by_day(challenge.id, day_number)
        completed_days = await self.reading_service.count_completed_challenge_days(
            telegram_id=telegram_id,
            challenge_id=challenge.id,
        )
        missing_posts = await self.reading_service.get_missing_days(
            telegram_id=telegram_id,
            challenge_id=challenge.id,
        )

        reading: ReadingSummary | None = None
        if post is None or not post.is_published:
            status = DashboardStatus.POST_NOT_PUBLISHED
        else:
            reading = ReadingSummary(
                id=post.id,
                title=post.title or "قراءة اليوم",
                pages_from=post.pages_from,
                pages_to=post.pages_to,
                xp_reward=max(int(post.xp_reward or 0), 0),
            )
            completed = await self.reading_service.has_completed_post(
                telegram_id=telegram_id,
                daily_post_id=post.id,
            )
            status = DashboardStatus.COMPLETED if completed else DashboardStatus.AVAILABLE

        snapshot = DashboardSnapshot(
            reader=reader,
            status=status,
            challenge=ChallengeSummary(id=challenge.id, title=challenge.title),
            reading=reading,
            day_number=day_number,
            total_days=total_days,
            completed_days=max(int(completed_days), 0),
            missing_days_count=len(missing_posts),
            seconds_remaining=seconds_remaining,
        )
        logger.debug(
            "Dashboard snapshot built in %.2f ms (telegram_id=%s, status=%s)",
            (perf_counter() - started_at) * 1000,
            telegram_id,
            snapshot.status,
        )
        return snapshot

    async def build_cached(
        self,
        *,
        telegram_id: int,
        current_date: date | None = None,
        force_refresh: bool = False,
    ) -> DashboardSnapshot:
        """Build a snapshot with a short-lived cache for repeated opens."""
        if current_date is None and not force_refresh:
            cached = dashboard_cache.get(telegram_id)
            if cached is not None:
                logger.debug("Dashboard cache hit (telegram_id=%s)", telegram_id)
                return cached

        snapshot = await self.build(telegram_id=telegram_id, current_date=current_date)
        if current_date is None:
            dashboard_cache.set(telegram_id, snapshot)
        return snapshot

    async def get_snapshot(
        self,
        *,
        telegram_id: int,
        current_date: date | None = None,
    ) -> DashboardSnapshot:
        """Backward-compatible alias for earlier dashboard integrations."""
        return await self.build_cached(telegram_id=telegram_id, current_date=current_date)
