from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.daily_post import DailyPost
from app.repositories.daily_post_repository import DailyPostRepository
from app.services.challenge_service import ChallengeService
from app.utils.time import challenge_day_number, challenge_reading_date, get_today


class DailyPostService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repository = DailyPostRepository(session)
        self.challenge_service = ChallengeService(session)

    async def create_draft(
        self,
        *,
        challenge_id: int,
        reading_date: date,
        title: str,
        content: str,
        pages_from: int | None = None,
        pages_to: int | None = None,
        discussion_question: str | None = None,
        xp_reward: int | None = None,
        image_file_id: str | None = None,
        resources_text: str | None = None,
        resources_file_id: str | None = None,
        resources_file_type: str | None = None,
    ) -> DailyPost:
        challenge = await self.challenge_service.get_challenge(challenge_id)
        day_number = challenge_day_number(challenge.start_date, reading_date)
        reading_date = challenge_reading_date(challenge.start_date, day_number)

        if not challenge.is_active:
            raise ValueError("لا يمكن إنشاء منشور لتحدٍ متوقف.")

        if not challenge.start_date <= reading_date <= challenge.end_date:
            raise ValueError("تاريخ المنشور خارج فترة التحدي.")

        existing_post = await self.repository.get_by_day(
            challenge_id,
            day_number,
        )
        if existing_post is not None:
            raise ValueError("يوجد منشور لهذا التحدي في هذا التاريخ بالفعل.")

        title = title.strip()
        if not title:
            raise ValueError("عنوان المنشور مطلوب.")
        if len(title) > 200:
            raise ValueError("عنوان المنشور يجب ألا يتجاوز 200 حرفًا.")

        content = content.strip()
        if not content:
            raise ValueError("نص المنشور مطلوب.")

        self._validate_pages(pages_from, pages_to)

        if discussion_question is not None:
            discussion_question = discussion_question.strip() or None

        if image_file_id is not None:
            image_file_id = image_file_id.strip() or None

        resources_text = (resources_text or "").strip() or None
        resources_file_id = (resources_file_id or "").strip() or None
        resources_file_type = (resources_file_type or "").strip() or None
        if resources_file_type not in {None, "document", "photo"}:
            raise ValueError("نوع ملف الموارد غير مدعوم.")
        if resources_file_type and not resources_file_id:
            raise ValueError("معرّف ملف الموارد مفقود.")

        reward = challenge.daily_xp if xp_reward is None else xp_reward
        self._validate_xp(reward)

        post = await self.repository.create(
            challenge_id=challenge_id,
            day_number=day_number,
            reading_date=reading_date,
            title=title,
            content=content,
            pages_from=pages_from,
            pages_to=pages_to,
            discussion_question=discussion_question,
            xp_reward=reward,
            image_file_id=image_file_id,
            chat_id=None,
            message_id=None,
            discussion_chat_id=None,
            discussion_message_id=None,
            resources_text=resources_text,
            resources_file_id=resources_file_id,
            resources_file_type=resources_file_type,
            resources_chat_id=None,
            resources_message_id=None,
            is_open=True,
            is_published=False,
            published_at=None,
        )
        await self.session.commit()
        return post

    async def get_post(self, post_id: int) -> DailyPost:
        post = await self.repository.get_by_id(post_id)
        if post is None:
            raise ValueError("المنشور غير موجود.")
        return post

    async def get_post_by_day(
        self,
        challenge_id: int,
        day_number: int,
    ) -> DailyPost | None:
        if day_number < 1:
            return None
        return await self.repository.get_by_day(challenge_id, day_number)

    async def get_post_by_date(
        self,
        challenge_id: int,
        reading_date: date,
    ) -> DailyPost | None:
        # Compatibility API: date is converted to the authoritative day number.
        challenge = await self.challenge_service.get_challenge(challenge_id)
        day_number = challenge_day_number(challenge.start_date, reading_date)
        return await self.get_post_by_day(challenge_id, day_number)

    async def get_today_post(self, challenge_id: int) -> DailyPost | None:
        return await self.get_post_by_date(challenge_id, get_today())

    async def get_latest_draft(
        self,
        challenge_id: int,
    ) -> DailyPost | None:
        return await self.repository.get_draft(challenge_id)

    async def get_challenge_posts(
        self,
        challenge_id: int,
    ) -> list[DailyPost]:
        await self.challenge_service.get_challenge(challenge_id)
        return await self.repository.get_all(challenge_id)

    async def update_draft(
        self,
        *,
        post_id: int,
        title: str | None = None,
        content: str | None = None,
        pages_from: int | None = None,
        pages_to: int | None = None,
        discussion_question: str | None = None,
        xp_reward: int | None = None,
        image_file_id: str | None = None,
        resources_text: str | None = None,
        resources_file_id: str | None = None,
        resources_file_type: str | None = None,
    ) -> DailyPost:
        post = await self.get_post(post_id)

        if post.is_published:
            raise ValueError("لا يمكن تعديل منشور منشور بهذه العملية.")

        update_data: dict[str, object | None] = {}

        if title is not None:
            title = title.strip()
            if not title:
                raise ValueError("عنوان المنشور لا يمكن أن يكون فارغًا.")
            if len(title) > 200:
                raise ValueError("عنوان المنشور يجب ألا يتجاوز 200 حرفًا.")
            update_data["title"] = title

        if content is not None:
            content = content.strip()
            if not content:
                raise ValueError("نص المنشور لا يمكن أن يكون فارغًا.")
            update_data["content"] = content

        new_pages_from = (
            pages_from if pages_from is not None else post.pages_from
        )
        new_pages_to = pages_to if pages_to is not None else post.pages_to
        self._validate_pages(new_pages_from, new_pages_to)

        if pages_from is not None:
            update_data["pages_from"] = pages_from
        if pages_to is not None:
            update_data["pages_to"] = pages_to

        if discussion_question is not None:
            update_data["discussion_question"] = (
                discussion_question.strip() or None
            )

        if xp_reward is not None:
            self._validate_xp(xp_reward)
            update_data["xp_reward"] = xp_reward

        if image_file_id is not None:
            update_data["image_file_id"] = image_file_id.strip() or None

        if resources_text is not None:
            update_data["resources_text"] = resources_text.strip() or None
        if resources_file_id is not None:
            update_data["resources_file_id"] = resources_file_id.strip() or None
        if resources_file_type is not None:
            normalized_type = resources_file_type.strip() or None
            if normalized_type not in {None, "document", "photo"}:
                raise ValueError("نوع ملف الموارد غير مدعوم.")
            update_data["resources_file_type"] = normalized_type

        post = await self.repository.update(post, **update_data)
        await self.session.commit()
        return post

    async def mark_published(
        self,
        post_id: int,
        *,
        chat_id: int,
        message_id: int,
    ) -> DailyPost:
        post = await self.get_post(post_id)

        if post.is_published:
            raise ValueError("تم نشر هذا المنشور مسبقًا.")

        post = await self.repository.publish(
            post,
            chat_id=chat_id,
            message_id=message_id,
        )
        await self.session.commit()
        return post

    async def mark_discussion_published(
        self,
        post_id: int,
        *,
        discussion_chat_id: int,
        discussion_message_id: int,
    ) -> DailyPost:
        post = await self.get_post(post_id)

        if not post.is_published:
            raise ValueError("يجب نشر منشور القراءة أولًا.")

        if (
            post.discussion_chat_id is not None
            or post.discussion_message_id is not None
        ):
            raise ValueError("تم نشر مناقشة هذا المنشور مسبقًا.")

        post = await self.repository.save_discussion(
            post,
            discussion_chat_id=discussion_chat_id,
            discussion_message_id=discussion_message_id,
        )
        await self.session.commit()
        return post

    async def mark_resources_published(
        self,
        post_id: int,
        *,
        resources_chat_id: int,
        resources_message_id: int,
    ) -> DailyPost:
        post = await self.get_post(post_id)

        if not post.is_published:
            raise ValueError("يجب نشر منشور القراءة أولًا.")

        if post.resources_chat_id is not None or post.resources_message_id is not None:
            raise ValueError("تم نشر موارد هذا المنشور مسبقًا.")

        post = await self.repository.save_resources(
            post,
            resources_chat_id=resources_chat_id,
            resources_message_id=resources_message_id,
        )
        await self.session.commit()
        return post

    async def delete_draft(self, post_id: int) -> None:
        post = await self.get_post(post_id)

        if post.is_published:
            raise ValueError("لا يمكن حذف منشور منشور بهذه العملية.")

        await self.repository.delete(post)
        await self.session.commit()

    @staticmethod
    def _validate_pages(
        pages_from: int | None,
        pages_to: int | None,
    ) -> None:
        if pages_from is not None and pages_from < 0:
            raise ValueError("صفحة البداية لا يمكن أن تكون سالبة.")

        if pages_to is not None and pages_to < 0:
            raise ValueError("صفحة النهاية لا يمكن أن تكون سالبة.")

        if (
            pages_from is not None
            and pages_to is not None
            and pages_to < pages_from
        ):
            raise ValueError("صفحة النهاية لا يمكن أن تكون قبل صفحة البداية.")

    @staticmethod
    def _validate_xp(xp_reward: int) -> None:
        if xp_reward < 0:
            raise ValueError("نقاط XP لا يمكن أن تكون سالبة.")

        if xp_reward > 10_000:
            raise ValueError("عدد نقاط XP كبير جدًا.")