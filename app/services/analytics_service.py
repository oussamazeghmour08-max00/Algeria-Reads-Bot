from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog
from app.models.user import User
from app.services.progress_service import ProgressService
from app.ui.text import normalize_display_name

Period = Literal["daily", "weekly", "monthly"]


@dataclass(frozen=True)
class ActivityStats:
    readings: int
    pages: int
    xp: int
    score: int


@dataclass(frozen=True)
class LeaderboardEntry:
    position: int
    user_id: int
    full_name: str
    username: str | None
    readings: int
    pages: int
    xp: int
    score: int
    level: int = 1
    title: str = "مستكشف"
    title_icon: str = "🌱"


@dataclass(frozen=True)
class Badge:
    code: str
    icon: str
    title: str
    description: str
    unlocked: bool
    progress: int
    target: int


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @staticmethod
    def period_range(period: Period, today: date) -> tuple[date, date]:
        if period == "daily":
            return today, today
        if period == "weekly":
            # Algeria Reads week: Friday through Thursday.
            # Python weekday: Monday=0 ... Friday=4.
            days_since_friday = (today.weekday() - 4) % 7
            start = today - timedelta(days=days_since_friday)
            return start, start + timedelta(days=6)
        if period == "monthly":
            start = today.replace(day=1)
            if start.month == 12:
                next_month = start.replace(year=start.year + 1, month=1)
            else:
                next_month = start.replace(month=start.month + 1)
            return start, next_month - timedelta(days=1)
        raise ValueError("فترة الإحصائيات غير صحيحة.")

    @staticmethod
    def _pages_expression():
        return case(
            (
                (DailyPost.pages_from.is_not(None))
                & (DailyPost.pages_to.is_not(None)),
                DailyPost.pages_to - DailyPost.pages_from + 1,
            ),
            else_=0,
        )

    @staticmethod
    def calculate_score(*, xp: int, readings: int, pages: int) -> int:
        # XP هو الأساس، مع مكافأة للاستمرارية وعدد الصفحات.
        return max(xp, 0) + max(readings, 0) * 5 + max(pages, 0) // 10

    async def get_period_stats(
        self,
        *,
        telegram_id: int,
        period: Period,
        today: date,
    ) -> ActivityStats:
        start, end = self.period_range(period, today)
        pages_expr = self._pages_expression()
        result = await self.session.execute(
            select(
                func.count(ReadingLog.id),
                func.coalesce(func.sum(pages_expr), 0),
                func.coalesce(func.sum(ReadingLog.xp_earned), 0),
            )
            .join(User, User.id == ReadingLog.user_id)
            .join(DailyPost, DailyPost.id == ReadingLog.daily_post_id)
            .where(
                User.telegram_id == telegram_id,
                ReadingLog.reading_date >= start,
                ReadingLog.reading_date <= end,
            )
        )
        readings, pages, xp = result.one()
        readings_i = int(readings or 0)
        pages_i = int(pages or 0)
        xp_i = int(xp or 0)
        return ActivityStats(
            readings=readings_i,
            pages=pages_i,
            xp=xp_i,
            score=self.calculate_score(
                xp=xp_i,
                readings=readings_i,
                pages=pages_i,
            ),
        )

    async def get_total_pages(self, *, telegram_id: int) -> int:
        pages_expr = self._pages_expression()
        result = await self.session.execute(
            select(func.coalesce(func.sum(pages_expr), 0))
            .join(ReadingLog, ReadingLog.daily_post_id == DailyPost.id)
            .join(User, User.id == ReadingLog.user_id)
            .where(User.telegram_id == telegram_id)
        )
        return int(result.scalar_one() or 0)

    async def get_leaderboard(
        self,
        *,
        period: Period,
        today: date,
        limit: int = 10,
    ) -> list[LeaderboardEntry]:
        """Return the ranking for all active users, including users with zero activity.

        Date filters are placed inside the OUTER JOIN so users are not removed when
        they have no reading log during the selected period.
        """
        start, end = self.period_range(period, today)
        pages_expr = self._pages_expression()

        rows = await self.session.execute(
            select(
                User.id,
                User.full_name,
                User.username,
                User.total_xp,
                func.count(ReadingLog.id).label("readings"),
                func.coalesce(func.sum(pages_expr), 0).label("pages"),
                func.coalesce(func.sum(ReadingLog.xp_earned), 0).label("xp"),
            )
            .outerjoin(
                ReadingLog,
                (ReadingLog.user_id == User.id)
                & (ReadingLog.reading_date >= start)
                & (ReadingLog.reading_date <= end),
            )
            .outerjoin(DailyPost, DailyPost.id == ReadingLog.daily_post_id)
            .where(User.is_active.is_(True))
            .group_by(User.id, User.full_name, User.username, User.total_xp)
        )

        entries: list[LeaderboardEntry] = []
        for user_id, full_name, username, total_xp, readings, pages, xp in rows.all():
            readings_i = int(readings or 0)
            pages_i = int(pages or 0)
            xp_i = int(xp or 0)
            progress = ProgressService.get_progress(int(total_xp or 0))
            entries.append(
                LeaderboardEntry(
                    position=0,
                    user_id=int(user_id),
                    full_name=normalize_display_name(
                        full_name or username,
                        fallback=f"قارئ {int(user_id)}",
                    ),
                    username=username,
                    readings=readings_i,
                    pages=pages_i,
                    xp=xp_i,
                    score=self.calculate_score(
                        xp=xp_i,
                        readings=readings_i,
                        pages=pages_i,
                    ),
                    level=progress.level,
                    title=progress.title,
                    title_icon=progress.title_icon,
                )
            )

        # Stable and deterministic order, even when several readers have the same score.
        entries.sort(
            key=lambda item: (
                -item.score,
                -item.xp,
                -item.pages,
                -item.readings,
                item.full_name.casefold(),
                item.user_id,
            )
        )
        return [
            LeaderboardEntry(**{**entry.__dict__, "position": index})
            for index, entry in enumerate(entries[: max(limit, 1)], start=1)
        ]

    async def get_user_rank(
        self,
        *,
        telegram_id: int,
        period: Period,
        today: date,
    ) -> tuple[int | None, ActivityStats]:
        user = await self.session.scalar(
            select(User).where(User.telegram_id == telegram_id)
        )
        stats = await self.get_period_stats(
            telegram_id=telegram_id,
            period=period,
            today=today,
        )
        if user is None or not user.is_active:
            return None, stats

        entries = await self.get_leaderboard(
            period=period,
            today=today,
            limit=100000,
        )
        for entry in entries:
            if entry.user_id == user.id:
                return entry.position, stats
        return None, stats

    async def get_badges(self, *, telegram_id: int) -> list[Badge]:
        user = await self.session.scalar(
            select(User).where(User.telegram_id == telegram_id)
        )
        if user is None:
            raise ValueError("لم يتم العثور على المستخدم.")

        pages = await self.get_total_pages(telegram_id=telegram_id)
        readings = max(int(user.total_reading_days), 0)
        xp = max(int(user.total_xp), 0)
        streak = max(int(user.best_streak), 0)

        definitions = (
            ("first_read", "🌱", "الخطوة الأولى", "أكمل أول قراءة.", readings, 1),
            ("reader_10", "📚", "قارئ نشيط", "أكمل 10 قراءات.", readings, 10),
            ("reader_50", "🏆", "قارئ محترف", "أكمل 50 قراءة.", readings, 50),
            ("pages_100", "📖", "مئة صفحة", "اقرأ 100 صفحة.", pages, 100),
            ("pages_500", "📘", "خمسمئة صفحة", "اقرأ 500 صفحة.", pages, 500),
            ("pages_1000", "📙", "ألف صفحة", "اقرأ 1000 صفحة.", pages, 1000),
            ("streak_3", "🔥", "بداية ثابتة", "حافظ على سلسلة 3 أيام.", streak, 3),
            ("streak_7", "🔥", "قارئ مثابر", "حافظ على سلسلة 7 أيام.", streak, 7),
            ("streak_30", "👑", "سلسلة أسطورية", "حافظ على سلسلة 30 يومًا.", streak, 30),
            ("xp_100", "⭐", "بداية قوية", "اجمع 100 XP.", xp, 100),
            ("xp_500", "🌟", "قارئ متميز", "اجمع 500 XP.", xp, 500),
            ("xp_1000", "💎", "جامع النقاط", "اجمع 1000 XP.", xp, 1000),
        )
        badges = [
            Badge(
                code=code,
                icon=icon,
                title=title,
                description=description,
                unlocked=True,
                progress=target,
                target=target,
            )
            for code, icon, title, description, progress, target in definitions
            if progress >= target
        ]
        return badges
