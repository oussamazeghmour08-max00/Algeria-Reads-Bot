from datetime import date, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_post import DailyPost
from app.utils.time import get_today


class DailyPostRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, **data: Any) -> DailyPost:
        post = DailyPost(**data)
        self.session.add(post)
        await self.session.flush()
        await self.session.refresh(post)
        return post

    async def get_by_id(self, post_id: int) -> DailyPost | None:
        result = await self.session.execute(
            select(DailyPost).where(DailyPost.id == post_id)
        )
        return result.scalar_one_or_none()

    async def get_by_day(
        self,
        challenge_id: int,
        day_number: int,
    ) -> DailyPost | None:
        result = await self.session.execute(
            select(DailyPost).where(
                DailyPost.challenge_id == challenge_id,
                DailyPost.day_number == day_number,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_date(
        self,
        challenge_id: int,
        reading_date: date,
    ) -> DailyPost | None:
        result = await self.session.execute(
            select(DailyPost).where(
                DailyPost.challenge_id == challenge_id,
                DailyPost.reading_date == reading_date,
            )
        )
        return result.scalar_one_or_none()

    async def get_today(self, challenge_id: int) -> DailyPost | None:
        return await self.get_by_date(challenge_id, get_today())

    async def get_draft(self, challenge_id: int) -> DailyPost | None:
        result = await self.session.execute(
            select(DailyPost)
            .where(
                DailyPost.challenge_id == challenge_id,
                DailyPost.is_published.is_(False),
            )
            .order_by(DailyPost.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_all(self, challenge_id: int) -> list[DailyPost]:
        result = await self.session.execute(
            select(DailyPost)
            .where(DailyPost.challenge_id == challenge_id)
            .order_by(DailyPost.day_number.desc())
        )
        return list(result.scalars().all())

    async def update(self, post: DailyPost, **data: Any) -> DailyPost:
        for field, value in data.items():
            if hasattr(post, field):
                setattr(post, field, value)

        await self.session.flush()
        await self.session.refresh(post)
        return post

    async def publish(
        self,
        post: DailyPost,
        *,
        chat_id: int,
        message_id: int,
        published_at: datetime | None = None,
    ) -> DailyPost:
        post.chat_id = chat_id
        post.message_id = message_id
        post.is_published = True
        post.published_at = published_at or datetime.utcnow()
        await self.session.flush()
        await self.session.refresh(post)
        return post

    async def save_discussion(
        self,
        post: DailyPost,
        *,
        discussion_chat_id: int,
        discussion_message_id: int,
    ) -> DailyPost:
        post.discussion_chat_id = discussion_chat_id
        post.discussion_message_id = discussion_message_id
        await self.session.flush()
        await self.session.refresh(post)
        return post

    async def save_resources(
        self,
        post: DailyPost,
        *,
        resources_chat_id: int,
        resources_message_id: int,
    ) -> DailyPost:
        post.resources_chat_id = resources_chat_id
        post.resources_message_id = resources_message_id
        await self.session.flush()
        await self.session.refresh(post)
        return post

    async def delete(self, post: DailyPost) -> None:
        await self.session.delete(post)
        await self.session.flush()