from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.achievement import Achievement
from app.repositories.achievement_repository import AchievementRepository


ACHIEVEMENT_DEFINITIONS: tuple[dict[str, object], ...] = (
    {
        "code": "FIRST_READ",
        "title": "أول قراءة",
        "description": "أكملت أول قراءة لك في الجزائر تقرأ.",
        "icon": "📖",
        "reward_xp": 10,
        "hidden": False,
    },
    {
        "code": "STREAK_3",
        "title": "بداية ثابتة",
        "description": "حافظت على سلسلة قراءة لمدة 3 أيام.",
        "icon": "🔥",
        "reward_xp": 25,
        "hidden": False,
    },
    {
        "code": "FIRST_BOOK",
        "title": "أول كتاب",
        "description": "أكملت أول كتاب لك.",
        "icon": "📚",
        "reward_xp": 100,
        "hidden": False,
    },
    {
        "code": "XP_100",
        "title": "بداية قوية",
        "description": "وصلت إلى 100 نقطة خبرة.",
        "icon": "⭐",
        "reward_xp": 20,
        "hidden": False,
    },
    {
        "code": "TOP_3",
        "title": "على منصة التتويج",
        "description": "دخلت قائمة أفضل ثلاثة قراء.",
        "icon": "🏆",
        "reward_xp": 30,
        "hidden": False,
    },
)


async def seed_achievements(session: AsyncSession, *, commit: bool = True) -> int:
    """Insert missing achievement definitions and return the inserted count."""

    repository = AchievementRepository(session)
    inserted = 0

    for definition in ACHIEVEMENT_DEFINITIONS:
        code = str(definition["code"])
        if await repository.get_by_code(code) is not None:
            continue
        session.add(Achievement(**definition))
        inserted += 1

    if inserted:
        await session.flush()
    if commit:
        await session.commit()
    return inserted
