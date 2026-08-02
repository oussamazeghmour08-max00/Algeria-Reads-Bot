from datetime import date

from sqlalchemy import exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog


class ReadingLogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        user_id: int,
        challenge_id: int,
        daily_post_id: int,
        reading_date: date,
        xp_earned: int,
        is_late: bool = False,
        telegram_message_id: int | None = None,
    ) -> ReadingLog:
        reading_log = ReadingLog(
            user_id=user_id,
            challenge_id=challenge_id,
            daily_post_id=daily_post_id,
            reading_date=reading_date,
            xp_earned=xp_earned,
            is_late=is_late,
            telegram_message_id=telegram_message_id,
        )
        self.session.add(reading_log)
        await self.session.flush()
        await self.session.refresh(reading_log)
        return reading_log

    async def get_user_post_log(
        self,
        *,
        user_id: int,
        daily_post_id: int,
    ) -> ReadingLog | None:
        result = await self.session.execute(
            select(ReadingLog).where(
                ReadingLog.user_id == user_id,
                ReadingLog.daily_post_id == daily_post_id,
            )
        )
        return result.scalar_one_or_none()

    async def has_reading_on_date(
        self,
        *,
        user_id: int,
        reading_date: date,
    ) -> bool:
        result = await self.session.execute(
            select(ReadingLog.id)
            .where(
                ReadingLog.user_id == user_id,
                ReadingLog.reading_date == reading_date,
            )
            .limit(1)
        )
        return result.scalar_one_or_none() is not None

    async def get_latest_reading_before(
        self,
        *,
        user_id: int,
        reading_date: date,
    ) -> ReadingLog | None:
        result = await self.session.execute(
            select(ReadingLog)
            .where(
                ReadingLog.user_id == user_id,
                ReadingLog.reading_date < reading_date,
            )
            .order_by(
                ReadingLog.reading_date.desc(),
                ReadingLog.completed_at.desc(),
            )
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_user_logs(
        self,
        user_id: int,
        limit: int = 30,
    ) -> list[ReadingLog]:
        result = await self.session.execute(
            select(ReadingLog)
            .where(ReadingLog.user_id == user_id)
            .order_by(
                ReadingLog.reading_date.desc(),
                ReadingLog.completed_at.desc(),
            )
            .limit(limit)
        )
        return list(result.scalars().all())


    async def count_completed_challenge_days(
        self,
        *,
        user_id: int,
        challenge_id: int,
    ) -> int:
        result = await self.session.execute(
            select(func.count(ReadingLog.id)).where(
                ReadingLog.user_id == user_id,
                ReadingLog.challenge_id == challenge_id,
            )
        )
        return int(result.scalar_one() or 0)

    async def count_available_challenge_days(
        self,
        *,
        challenge_id: int,
        through_date: date,
    ) -> int:
        result = await self.session.execute(
            select(func.count(DailyPost.id)).where(
                DailyPost.challenge_id == challenge_id,
                DailyPost.is_published.is_(True),
                DailyPost.reading_date <= through_date,
            )
        )
        return int(result.scalar_one() or 0)

    async def get_missing_posts(
        self,
        *,
        user_id: int,
        challenge_id: int,
        before_date: date,
    ) -> list[DailyPost]:
        completed_post_exists = exists(
            select(ReadingLog.id).where(
                ReadingLog.user_id == user_id,
                ReadingLog.daily_post_id == DailyPost.id,
            )
        )

        result = await self.session.execute(
            select(DailyPost)
            .where(
                DailyPost.challenge_id == challenge_id,
                DailyPost.is_published.is_(True),
                DailyPost.is_open.is_(True),
                DailyPost.reading_date < before_date,
                ~completed_post_exists,
            )
            .order_by(DailyPost.reading_date.asc(), DailyPost.id.asc())
        )
        return list(result.scalars().all())
