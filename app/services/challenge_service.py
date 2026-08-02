from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import Challenge
from app.repositories.challenge_repository import ChallengeRepository
from app.utils.time import get_today


class ChallengeService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = ChallengeRepository(session)

    async def create_challenge(
        self,
        *,
        title: str,
        description: str | None,
        start_date: date,
        end_date: date,
        daily_xp: int = 10,
    ) -> Challenge:
        title = title.strip()
        if not title:
            raise ValueError("عنوان التحدي مطلوب.")
        if len(title) > 150:
            raise ValueError("عنوان التحدي يجب ألا يتجاوز 150 حرفًا.")
        if description is not None:
            description = description.strip() or None
        if end_date < start_date:
            raise ValueError("تاريخ نهاية التحدي يجب أن يكون بعد تاريخ البداية أو مساويًا له.")
        if daily_xp < 0:
            raise ValueError("نقاط XP اليومية لا يمكن أن تكون سالبة.")
        return await self.repository.create(
            title=title, description=description, start_date=start_date,
            end_date=end_date, daily_xp=daily_xp, is_active=True,
        )

    async def get_challenge(self, challenge_id: int) -> Challenge:
        challenge = await self.repository.get_by_id(challenge_id)
        if challenge is None:
            raise ValueError("التحدي غير موجود.")
        return challenge

    async def get_all_challenges(self) -> list[Challenge]:
        return await self.repository.get_all()

    async def get_active_challenges(self) -> list[Challenge]:
        return await self.repository.get_active()

    async def get_current_challenge(
        self, current_date: date | None = None,
    ) -> Challenge | None:
        return await self.repository.get_current(current_date or get_today())

    async def update_challenge(
        self, *, challenge_id: int, title: str | None = None,
        description: str | None = None, start_date: date | None = None,
        end_date: date | None = None, daily_xp: int | None = None,
    ) -> Challenge:
        challenge = await self.get_challenge(challenge_id)
        if title is not None:
            title = title.strip()
            if not title:
                raise ValueError("عنوان التحدي لا يمكن أن يكون فارغًا.")
            if len(title) > 150:
                raise ValueError("عنوان التحدي يجب ألا يتجاوز 150 حرفًا.")
        if description is not None:
            description = description.strip() or None
        new_start_date = start_date or challenge.start_date
        new_end_date = end_date or challenge.end_date
        if new_end_date < new_start_date:
            raise ValueError("تاريخ نهاية التحدي يجب أن يكون بعد تاريخ البداية أو مساويًا له.")
        if daily_xp is not None and daily_xp < 0:
            raise ValueError("نقاط XP اليومية لا يمكن أن تكون سالبة.")
        return await self.repository.update(
            challenge, title=title, description=description,
            start_date=start_date, end_date=end_date, daily_xp=daily_xp,
        )

    async def update_description(
        self, challenge_id: int, description: str | None,
    ) -> Challenge:
        challenge = await self.get_challenge(challenge_id)
        if description is not None:
            description = description.strip() or None
        return await self.repository.set_description(challenge, description)

    async def activate_challenge(self, challenge_id: int) -> Challenge:
        challenge = await self.get_challenge(challenge_id)
        if challenge.is_active:
            return challenge
        return await self.repository.set_active(challenge, True)

    async def deactivate_challenge(self, challenge_id: int) -> Challenge:
        challenge = await self.get_challenge(challenge_id)
        if not challenge.is_active:
            return challenge
        return await self.repository.set_active(challenge, False)

    async def delete_challenge(self, challenge_id: int) -> None:
        challenge = await self.get_challenge(challenge_id)
        await self.repository.delete(challenge)