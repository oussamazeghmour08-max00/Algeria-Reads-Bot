from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import Challenge
from app.models.reading_agenda import ReadingAgendaDay
from app.utils.time import challenge_day_number


class AgendaService:
    """Read-only agenda access for user-facing challenge screens."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_for_day(
        self,
        challenge_id: int,
        day_number: int,
    ) -> ReadingAgendaDay | None:
        if day_number < 1:
            return None
        result = await self.session.execute(
            select(ReadingAgendaDay).where(
                ReadingAgendaDay.challenge_id == challenge_id,
                ReadingAgendaDay.day_number == day_number,
            )
        )
        return result.scalar_one_or_none()

    async def get_for_date(
        self,
        challenge: Challenge,
        reading_date: date,
    ) -> ReadingAgendaDay | None:
        return await self.get_for_day(
            challenge.id,
            challenge_day_number(challenge.start_date, reading_date),
        )
