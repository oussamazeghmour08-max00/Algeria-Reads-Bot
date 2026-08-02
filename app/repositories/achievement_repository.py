from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.achievement import Achievement
from app.models.user_achievement import UserAchievement


class AchievementRepository:
    """Database access for achievement definitions and user grants."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_all(self, *, include_hidden: bool = False) -> list[Achievement]:
        query = select(Achievement).order_by(Achievement.id.asc())
        if not include_hidden:
            query = query.where(Achievement.hidden.is_(False))
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_code(self, code: str) -> Achievement | None:
        result = await self.session.execute(
            select(Achievement).where(Achievement.code == code)
        )
        return result.scalar_one_or_none()

    async def has_achievement(self, *, user_id: int, achievement_id: int) -> bool:
        result = await self.session.execute(
            select(UserAchievement.id)
            .where(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == achievement_id,
            )
            .limit(1)
        )
        return result.scalar_one_or_none() is not None

    async def grant(
        self,
        *,
        user_id: int,
        achievement_id: int,
    ) -> UserAchievement:
        grant = UserAchievement(
            user_id=user_id,
            achievement_id=achievement_id,
        )
        self.session.add(grant)
        await self.session.flush()
        await self.session.refresh(grant)
        return grant

    async def get_user_achievements(self, user_id: int) -> list[UserAchievement]:
        result = await self.session.execute(
            select(UserAchievement)
            .options(selectinload(UserAchievement.achievement))
            .where(UserAchievement.user_id == user_id)
            .order_by(UserAchievement.earned_at.desc(), UserAchievement.id.desc())
        )
        return list(result.scalars().all())
