from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.achievement import Achievement
from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog
from app.models.user import User
from app.models.user_achievement import UserAchievement
from app.models.winner_award import WinnerAward
from app.repositories.achievement_repository import AchievementRepository
from app.services.analytics_service import AnalyticsService
from app.services.badge_service import BadgeService
from app.services.progress_service import ProgressService


@dataclass(frozen=True, slots=True)
class AchievementHall:
    best_rank: int | None
    longest_streak: int
    max_pages_day: int
    first_reading_date: date | None
    badge_count: int
    rarest_badge: str | None
    top_finishes: int


@dataclass(frozen=True, slots=True)
class GrantedAchievement:
    code: str
    title: str
    description: str
    icon: str
    reward_xp: int
    earned_at: object


class AchievementService:
    """Achievement grants plus the existing achievement-hall read model."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = AchievementRepository(session)
        self.analytics = AnalyticsService(session)

    async def grant_by_code(
        self,
        *,
        user: User,
        code: str,
        commit: bool = True,
    ) -> GrantedAchievement | None:
        """Grant an achievement exactly once and apply its XP reward once."""

        achievement = await self.repository.get_by_code(code)
        if achievement is None:
            raise ValueError(f"تعريف الإنجاز غير موجود: {code}")

        if await self.repository.has_achievement(
            user_id=user.id,
            achievement_id=achievement.id,
        ):
            return None

        try:
            grant = await self.repository.grant(
                user_id=user.id,
                achievement_id=achievement.id,
            )
            reward_xp = max(int(achievement.reward_xp or 0), 0)
            if reward_xp:
                user.total_xp = max(int(user.total_xp or 0), 0) + reward_xp
                user.level = ProgressService.calculate_level(user.total_xp)

            if commit:
                await self.session.commit()
                await self.session.refresh(user)
                await self.session.refresh(grant)
        except IntegrityError:
            await self.session.rollback()
            return None

        return self._to_granted(achievement, grant)

    async def check_user_state(
        self,
        *,
        user: User,
        books_completed: int = 0,
        best_rank: int | None = None,
        commit: bool = True,
    ) -> tuple[GrantedAchievement, ...]:
        """Evaluate the first five achievement rules against current user state."""

        candidates: list[str] = []
        if max(int(user.total_reading_days or 0), 0) >= 1:
            candidates.append("FIRST_READ")
        if max(int(user.best_streak or 0), 0) >= 3:
            candidates.append("STREAK_3")
        if max(int(books_completed), 0) >= 1:
            candidates.append("FIRST_BOOK")
        if max(int(user.total_xp or 0), 0) >= 100:
            candidates.append("XP_100")
        if best_rank is not None and 1 <= int(best_rank) <= 3:
            candidates.append("TOP_3")

        granted: list[GrantedAchievement] = []
        for code in candidates:
            item = await self.grant_by_code(user=user, code=code, commit=False)
            if item is not None:
                granted.append(item)

        if commit and granted:
            await self.session.commit()
            await self.session.refresh(user)

        return tuple(granted)

    async def get_user_achievements(self, user_id: int) -> list[UserAchievement]:
        return await self.repository.get_user_achievements(user_id)

    async def get_hall(self, telegram_id: int, today: date) -> AchievementHall:
        user = await self.session.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            raise ValueError("لم يتم العثور على المستخدم.")

        ranks: list[int] = []
        for period in ("daily", "weekly", "monthly"):
            rank, _ = await self.analytics.get_user_rank(
                telegram_id=telegram_id,
                period=period,
                today=today,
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
        rarest = max(badges, key=lambda badge: rarity_order.get(badge.rarity, 0), default=None)

        historical_firsts = int(
            await self.session.scalar(
                select(func.count(WinnerAward.id)).where(
                    WinnerAward.user_id == user.id,
                    WinnerAward.position == 1,
                )
            )
            or 0
        )
        historical_best = await self.session.scalar(
            select(func.min(WinnerAward.position)).where(WinnerAward.user_id == user.id)
        )

        return AchievementHall(
            best_rank=(
                int(historical_best)
                if historical_best is not None
                else (min(ranks) if ranks else None)
            ),
            longest_streak=max(int(user.best_streak or 0), 0),
            max_pages_day=max(daily_pages, default=0),
            first_reading_date=first_date,
            badge_count=len(badges),
            rarest_badge=f"{rarest.icon} {rarest.title}" if rarest else None,
            top_finishes=historical_firsts,
        )

    @staticmethod
    def _to_granted(
        achievement: Achievement,
        grant: UserAchievement,
    ) -> GrantedAchievement:
        return GrantedAchievement(
            code=achievement.code,
            title=achievement.title,
            description=achievement.description,
            icon=achievement.icon,
            reward_xp=max(int(achievement.reward_xp or 0), 0),
            earned_at=grant.earned_at,
        )
