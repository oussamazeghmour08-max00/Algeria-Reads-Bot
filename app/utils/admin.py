from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.repositories.user_repository import UserRepository


async def is_admin(
    session: AsyncSession,
    telegram_id: int,
) -> bool:
    """
    التحقق من صلاحية المشرف.

    يعتمد أولًا على ADMIN_IDS داخل ملف .env،
    ثم يتحقق من قيمة is_admin داخل قاعدة البيانات.
    """

    if telegram_id in settings.admin_ids:
        return True

    repository = UserRepository(session)

    user = await repository.get_by_telegram_id(
        telegram_id=telegram_id,
    )

    return user is not None and user.is_admin