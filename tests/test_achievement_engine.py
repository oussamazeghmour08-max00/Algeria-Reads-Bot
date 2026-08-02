import pytest

pytest.importorskip("aiosqlite")

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.models import *  # noqa: F401,F403
from app.models.user import User
from app.seeds.achievement_seed import seed_achievements
from app.services.achievement_service import AchievementService


async def _session() -> tuple[AsyncSession, object]:
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        poolclass=StaticPool,
    )
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    return factory(), engine


async def test_seed_is_idempotent() -> None:
    session, engine = await _session()
    try:
        assert await seed_achievements(session) == 5
        assert await seed_achievements(session) == 0
        definitions = await AchievementService(session).repository.get_all()
        assert [item.code for item in definitions] == [
            "FIRST_READ",
            "STREAK_3",
            "FIRST_BOOK",
            "XP_100",
            "TOP_3",
        ]
    finally:
        await session.close()
        await engine.dispose()


async def test_first_read_is_granted_once_and_rewards_xp_once() -> None:
    session, engine = await _session()
    try:
        await seed_achievements(session)
        user = User(
            telegram_id=1001,
            username="reader",
            full_name="قارئ",
            total_reading_days=1,
            total_xp=20,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        service = AchievementService(session)
        first = await service.check_user_state(user=user)
        second = await service.check_user_state(user=user)

        assert [item.code for item in first] == ["FIRST_READ"]
        assert second == ()
        assert user.total_xp == 30
        earned = await service.get_user_achievements(user.id)
        assert len(earned) == 1
        assert earned[0].achievement.code == "FIRST_READ"
    finally:
        await session.close()
        await engine.dispose()


async def test_state_rules_can_grant_multiple_achievements() -> None:
    session, engine = await _session()
    try:
        await seed_achievements(session)
        user = User(
            telegram_id=1002,
            full_name="Jean Reader",
            total_reading_days=1,
            best_streak=3,
            total_xp=100,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        granted = await AchievementService(session).check_user_state(
            user=user,
            books_completed=1,
            best_rank=2,
        )

        assert {item.code for item in granted} == {
            "FIRST_READ",
            "STREAK_3",
            "FIRST_BOOK",
            "XP_100",
            "TOP_3",
        }
        assert user.total_xp == 285
    finally:
        await session.close()
        await engine.dispose()
