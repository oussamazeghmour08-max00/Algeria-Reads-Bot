from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog
from app.models.user import User
from app.models.winner_award import WinnerAward
from app.services.analytics_service import AnalyticsService
from app.services.badge_service import BadgeService


@dataclass(frozen=True, slots=True)
class AchievementHall:
    best_rank: int | None
    longest_streak: int
    max_pages_day: int
    first_reading_date: date | None
    badge_count: int
    rarest_badge: str | None
    top_finishes: int


class AchievementService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.analytics = AnalyticsService(session)

    async def get_hall(self, telegram_id: int, today: date) -> AchievementHall:
        user = await self.session.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            raise ValueError("لم يتم العثور على المستخدم.")

        ranks: list[int] = []
        for period in ("daily", "weekly", "monthly"):
            rank, _ = await self.analytics.get_user_rank(
                telegram_id=telegram_id, period=period, today=today
            )
            if rank is not None:
                ranks.append(rank)

        pages_expr = AnalyticsService._pages_expression()
        rows = await self.session.execute(
            select(
                ReadingLog.reading_date,
                func.coalesce(func.sum(pages_expr), 0).label("pages"),
            )
            .join(User, User.id == ReadingLog.user_id)
            .join(DailyPost, DailyPost.id == ReadingLog.daily_post_id)
            .where(User.telegram_id == telegram_id)
            .group_by(ReadingLog.reading_date)
        )
        daily_pages = [int(row.pages or 0) for row in rows]
        first_date = await self.session.scalar(
            select(func.min(ReadingLog.reading_date))
            .join(User, User.id == ReadingLog.user_id)
            .where(User.telegram_id == telegram_id)
        )
        badges = await BadgeService(self.session).get_earned_badges(telegram_id)
        rarity_order = {"شائع": 1, "غير شائع": 2, "نادر": 3, "ملحمي": 4, "أسطوري": 5}
        rarest = max(badges, key=lambda b: rarity_order.get(b.rarity, 0), default=None)

        historical_firsts = int(await self.session.scalar(
            select(func.count(WinnerAward.id)).where(
                WinnerAward.user_id == user.id,
                WinnerAward.position == 1,
            )
        ) or 0)
        historical_best = await self.session.scalar(
            select(func.min(WinnerAward.position)).where(WinnerAward.user_id == user.id)
        )

        return AchievementHall(
            best_rank=int(historical_best) if historical_best is not None else (min(ranks) if ranks else None),
            longest_streak=max(int(user.best_streak or 0), 0),
            max_pages_day=max(daily_pages, default=0),
            first_reading_date=first_date,
            badge_count=len(badges),
            rarest_badge=f"{rarest.icon} {rarest.title}" if rarest else None,
            top_finishes=historical_firsts,
        )
