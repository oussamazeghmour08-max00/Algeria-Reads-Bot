from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.challenge import Challenge
from app.models.daily_post import DailyPost
from app.models.reading_log import ReadingLog
from app.models.reading_template import ReadingTemplate
from app.utils.time import challenge_day_number, challenge_reading_date, get_today


DEFAULT_TEMPLATES = (
    ("قراءة كتاب", "📚", "", 60, 10),
    ("رواية", "📖", "", 60, 10),
    ("ورد قرآني", "🕌", "", 30, 10),
    ("مقال", "📜", "", 30, 10),
    ("قالب مخصص", "✍️", "", 60, 10),
)


class ReadingAdminService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def seed_templates(self) -> None:
        count = int((await self.session.execute(select(func.count(ReadingTemplate.id)))).scalar_one())
        if count:
            return
        for name, icon, content_format, duration, xp in DEFAULT_TEMPLATES:
            self.session.add(ReadingTemplate(name=name, icon=icon, content_format=content_format, default_duration_minutes=duration, default_xp=xp))
        await self.session.commit()

    async def templates(self) -> list[ReadingTemplate]:
        await self.seed_templates()
        result = await self.session.execute(select(ReadingTemplate).where(ReadingTemplate.is_active.is_(True)).order_by(ReadingTemplate.id))
        return list(result.scalars().all())

    async def template(self, template_id: int) -> ReadingTemplate | None:
        return await self.session.get(ReadingTemplate, template_id)

    async def current_challenge(self) -> Challenge | None:
        today = get_today()
        result = await self.session.execute(select(Challenge).where(Challenge.is_active.is_(True), Challenge.start_date <= today, Challenge.end_date >= today).order_by(Challenge.id.desc()))
        challenge = result.scalars().first()
        if challenge:
            return challenge
        result = await self.session.execute(select(Challenge).where(Challenge.is_active.is_(True)).order_by(Challenge.id.desc()))
        return result.scalars().first()

    async def create(self, data: dict, *, publish_now: bool = False) -> DailyPost:
        challenge = await self.current_challenge()
        if challenge is None:
            raise ValueError("لا يوجد تحدٍّ نشط. أنشئ تحديًا أو فعّله أولًا.")
        scheduled_at = data.get("scheduled_at")
        reading_date = (scheduled_at.date() if scheduled_at else get_today())
        day_number = challenge_day_number(challenge.start_date, reading_date)
        reading_date = challenge_reading_date(challenge.start_date, day_number)
        exists = (await self.session.execute(select(DailyPost).where(DailyPost.challenge_id == challenge.id, DailyPost.day_number == day_number))).scalars().first()
        if exists:
            raise ValueError("توجد قراءة مسجلة لهذا التاريخ داخل التحدي الحالي.")
        post = DailyPost(
            challenge_id=challenge.id, day_number=day_number,
            reading_date=reading_date,
            title=data["title"], content=data["content"],
            pages_from=data.get("pages_from"), pages_to=data.get("pages_to"),
            image_file_id=data.get("image_file_id"), resources_text=data.get("resources_text"),
            xp_reward=int(data.get("xp_reward", challenge.daily_xp)),
            template_id=data.get("template_id"), scheduled_at=None if publish_now else scheduled_at,
            duration_minutes=int(data.get("duration_minutes", 60)), is_open=True,
        )
        self.session.add(post)
        await self.session.commit()
        await self.session.refresh(post)
        return post

    async def get(self, post_id: int) -> DailyPost | None:
        return await self.session.get(DailyPost, post_id)

    async def scheduled(self) -> list[DailyPost]:
        now = datetime.now(ZoneInfo(settings.timezone)).replace(tzinfo=None)
        result = await self.session.execute(select(DailyPost).where(DailyPost.is_published.is_(False), DailyPost.scheduled_at.is_not(None), DailyPost.scheduled_at >= now).order_by(DailyPost.scheduled_at).limit(30))
        return list(result.scalars().all())

    async def archive(self) -> list[DailyPost]:
        result = await self.session.execute(select(DailyPost).where(DailyPost.archived_at.is_not(None)).order_by(DailyPost.archived_at.desc()).limit(30))
        return list(result.scalars().all())

    async def current(self) -> DailyPost | None:
        result = await self.session.execute(select(DailyPost).where(DailyPost.is_published.is_(True), DailyPost.archived_at.is_(None)).order_by(DailyPost.published_at.desc()).limit(1))
        return result.scalars().first()

    async def due(self) -> list[DailyPost]:
        now = datetime.now(ZoneInfo(settings.timezone)).replace(tzinfo=None)
        result = await self.session.execute(select(DailyPost).where(DailyPost.is_published.is_(False), DailyPost.scheduled_at.is_not(None), DailyPost.scheduled_at <= now).order_by(DailyPost.scheduled_at).limit(10))
        return list(result.scalars().all())

    async def toggle_open(self, post: DailyPost) -> None:
        post.is_open = not post.is_open
        await self.session.commit()

    async def extend(self, post: DailyPost, minutes: int) -> None:
        post.duration_minutes += minutes
        await self.session.commit()

    async def archive_post(self, post: DailyPost) -> None:
        post.archived_at = datetime.utcnow()
        post.is_open = False
        await self.session.commit()

    async def delete_draft(self, post: DailyPost) -> None:
        if post.is_published:
            raise ValueError("لا يمكن حذف قراءة منشورة.")
        await self.session.delete(post)
        await self.session.commit()

    async def report(self, post_id: int) -> dict[str, int | float]:
        completed = int((await self.session.execute(select(func.count(ReadingLog.id)).where(ReadingLog.daily_post_id == post_id))).scalar_one())
        xp = int((await self.session.execute(select(func.coalesce(func.sum(ReadingLog.xp_earned), 0)).where(ReadingLog.daily_post_id == post_id))).scalar_one())
        return {"completed": completed, "xp": xp}
