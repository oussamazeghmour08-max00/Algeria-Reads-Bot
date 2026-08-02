from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import Challenge


class ChallengeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        title: str,
        description: str | None,
        start_date: date,
        end_date: date,
        daily_xp: int = 10,
        is_active: bool = True,
    ) -> Challenge:
        challenge = Challenge(
            title=title,
            description=description,
            start_date=start_date,
            end_date=end_date,
            daily_xp=daily_xp,
            is_active=is_active,
        )
        self.session.add(challenge)
        await self.session.commit()
        await self.session.refresh(challenge)
        return challenge

    async def get_by_id(self, challenge_id: int) -> Challenge | None:
        result = await self.session.execute(
            select(Challenge).where(Challenge.id == challenge_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Challenge]:
        result = await self.session.execute(
            select(Challenge).order_by(
                Challenge.start_date.desc(),
                Challenge.id.desc(),
            )
        )
        return list(result.scalars().all())

    async def get_active(self) -> list[Challenge]:
        result = await self.session.execute(
            select(Challenge)
            .where(Challenge.is_active.is_(True))
            .order_by(Challenge.start_date.desc(), Challenge.id.desc())
        )
        return list(result.scalars().all())

    async def get_current(self, current_date: date) -> Challenge | None:
        result = await self.session.execute(
            select(Challenge)
            .where(
                Challenge.is_active.is_(True),
                Challenge.start_date <= current_date,
                Challenge.end_date >= current_date,
            )
            .order_by(Challenge.start_date.desc(), Challenge.id.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def update(
        self,
        challenge: Challenge,
        *,
        title: str | None = None,
        description: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        daily_xp: int | None = None,
    ) -> Challenge:
        if title is not None:
            challenge.title = title
        if description is not None:
            challenge.description = description
        if start_date is not None:
            challenge.start_date = start_date
        if end_date is not None:
            challenge.end_date = end_date
        if daily_xp is not None:
            challenge.daily_xp = daily_xp
        await self.session.commit()
        await self.session.refresh(challenge)
        return challenge

    async def set_description(
        self,
        challenge: Challenge,
        description: str | None,
    ) -> Challenge:
        challenge.description = description
        await self.session.commit()
        await self.session.refresh(challenge)
        return challenge

    async def set_active(
        self,
        challenge: Challenge,
        is_active: bool,
    ) -> Challenge:
        challenge.is_active = is_active
        await self.session.commit()
        await self.session.refresh(challenge)
        return challenge

    async def delete(self, challenge: Challenge) -> None:
        await self.session.delete(challenge)
        await self.session.commit()