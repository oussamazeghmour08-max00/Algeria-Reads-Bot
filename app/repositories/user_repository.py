from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_telegram_id(
        self,
        telegram_id: int,
    ) -> User | None:
        result = await self.session.execute(
            select(User).where(
                User.telegram_id == telegram_id
            )
        )

        return result.scalar_one_or_none()

    async def create(
        self,
        telegram_id: int,
        username: str | None,
        full_name: str,
    ) -> User:
        current_time = datetime.utcnow()

        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            started_bot=True,
            is_active=True,
            last_seen_at=current_time,
            updated_at=current_time,
        )

        self.session.add(user)

        await self.session.commit()
        await self.session.refresh(user)

        return user

    async def update(
        self,
        user: User,
        username: str | None,
        full_name: str,
    ) -> User:
        current_time = datetime.utcnow()

        user.username = username
        user.full_name = full_name
        user.started_bot = True
        user.is_active = True
        user.last_seen_at = current_time
        user.updated_at = current_time

        await self.session.commit()
        await self.session.refresh(user)

        return user

    async def update_last_seen(
        self,
        user: User,
    ) -> User:
        current_time = datetime.utcnow()

        user.last_seen_at = current_time
        user.updated_at = current_time

        await self.session.commit()
        await self.session.refresh(user)

        return user