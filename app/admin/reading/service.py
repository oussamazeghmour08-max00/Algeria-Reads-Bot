from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import Challenge
from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog
from app.utils.time import get_today


class AdminReadingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def active_challenges(self) -> list[Challenge]:
        result = await self.session.execute(select(Challenge).where(Challenge.is_active.is_(True)).order_by(Challenge.start_date.desc()))
        return list(result.scalars().all())

    async def current(self) -> DailyPost | None:
        result = await self.session.execute(select(DailyPost).where(DailyPost.reading_date == get_today()).order_by(DailyPost.id.desc()))
        return result.scalars().first()

    async def drafts(self) -> list[DailyPost]:
        result = await self.session.execute(select(DailyPost).where(DailyPost.is_published.is_(False)).order_by(DailyPost.created_at.desc()).limit(30))
        return list(result.scalars().all())

    async def archive(self) -> list[DailyPost]:
        result = await self.session.execute(select(DailyPost).where(DailyPost.is_published.is_(True)).order_by(DailyPost.day_number.desc()).limit(50))
        return list(result.scalars().all())

    async def get(self, post_id: int) -> DailyPost | None:
        return await self.session.get(DailyPost, post_id)

    async def toggle_open(self, post_id: int) -> DailyPost:
        post = await self.session.get(DailyPost, post_id)
        if post is None:
            raise ValueError("القراءة غير موجودة.")
        if not post.is_published:
            raise ValueError("لا يمكن فتح أو إغلاق مسودة.")
        post.is_open = not post.is_open
        await self.session.commit()
        await self.session.refresh(post)
        return post

    async def delete_draft(self, post_id: int) -> None:
        post = await self.session.get(DailyPost, post_id)
        if post is None:
            raise ValueError("المسودة غير موجودة.")
        if post.is_published:
            raise ValueError("لا يمكن حذف قراءة منشورة.")
        await self.session.delete(post)
        await self.session.commit()

    async def report(self, post_id: int) -> dict[str, int | float]:
        post = await self.session.get(DailyPost, post_id)
        if post is None:
            raise ValueError("القراءة غير موجودة.")
        completed = int((await self.session.execute(select(func.count(ReadingLog.id)).where(ReadingLog.daily_post_id == post_id))).scalar_one())
        xp = completed * post.xp_reward
        return {"completed": completed, "xp": xp}
