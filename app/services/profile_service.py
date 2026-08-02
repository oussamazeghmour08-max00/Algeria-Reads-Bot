from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reading_log import ReadingLog
from app.models.user import User
from app.services.analytics_service import AnalyticsService
from app.services.badge_service import BadgeService, EarnedBadge
from app.services.progress_service import LevelProgress, ProgressService


@dataclass(frozen=True, slots=True)
class ReaderProfile:
    user: User
    progress: LevelProgress
    total_pages: int
    active_days: int
    average_pages: float
    weekly_rank: int | None
    weekly_score: int
    badges: list[EarnedBadge]


class ProfileService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.analytics = AnalyticsService(session)

    async def get_profile(self, telegram_id: int, today: date) -> ReaderProfile:
        user = await self.session.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            raise ValueError("لم يتم العثور على المستخدم.")
        total_pages = await self.analytics.get_total_pages(telegram_id=telegram_id)
        active_days = int(await self.session.scalar(
            select(func.count(func.distinct(ReadingLog.reading_date)))
            .join(User, User.id == ReadingLog.user_id)
            .where(User.telegram_id == telegram_id)
        ) or 0)
        rank, weekly = await self.analytics.get_user_rank(
            telegram_id=telegram_id, period="weekly", today=today
        )
        badges = await BadgeService(self.session).get_earned_badges(telegram_id)
        return ReaderProfile(
            user=user,
            progress=ProgressService.get_progress(int(user.total_xp or 0)),
            total_pages=total_pages,
            active_days=active_days,
            average_pages=(total_pages / active_days) if active_days else 0.0,
            weekly_rank=rank,
            weekly_score=weekly.score,
            badges=badges,
        )
