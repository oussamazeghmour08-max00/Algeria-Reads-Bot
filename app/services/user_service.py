from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user_repository import UserRepository


class UserService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = UserRepository(session)

    async def register_user(
        self,
        telegram_id: int,
        username: str | None,
        full_name: str,
    ) -> tuple[User, bool]:
        user = await self.repository.get_by_telegram_id(
            telegram_id
        )

        if user is None:
            created_user = await self.repository.create(
                telegram_id=telegram_id,
                username=username,
                full_name=full_name,
            )

            return created_user, True

        updated_user = await self.repository.update(
            user=user,
            username=username,
            full_name=full_name,
        )

        return updated_user, False

    async def get_user_by_telegram_id(
        self,
        telegram_id: int,
    ) -> User | None:
        return await self.repository.get_by_telegram_id(
            telegram_id
        )