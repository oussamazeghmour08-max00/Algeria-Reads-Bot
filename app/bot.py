import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.admin.bootstrap import bootstrap_admin_system
from app.core.config import settings
from app.core.logging import configure_logging
from app.database.init_db import init_db
from app.database.session import engine
from app.handlers.admin import router as admin_router
from app.handlers.challenge import router as challenge_router
from app.handlers.daily_post import router as daily_post_router
from app.handlers.start import router as start_router
from app.scheduler.leaderboard_scheduler import LeaderboardScheduler


async def run_bot() -> None:
    """تشغيل بوت الجزائر تقرأ."""

    configure_logging()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
        ),
    )

    dispatcher = Dispatcher()

    # يجب تسجيل راوتر المنشورات قبل راوتر التحديات.
    dispatcher.include_router(daily_post_router)
    dispatcher.include_router(challenge_router)
    dispatcher.include_router(admin_router)
    dispatcher.include_router(start_router)

    await init_db(engine)
    await bootstrap_admin_system()

    logging.info("بوت الجزائر تقرأ يعمل الآن")

    leaderboard_scheduler = LeaderboardScheduler(bot)
    scheduler_task = asyncio.create_task(
        leaderboard_scheduler.run(),
        name="leaderboard-scheduler",
    )

    try:
        await dispatcher.start_polling(bot)
    finally:
        leaderboard_scheduler.stop()
        scheduler_task.cancel()
        await asyncio.gather(scheduler_task, return_exceptions=True)
        await engine.dispose()
        await bot.session.close()