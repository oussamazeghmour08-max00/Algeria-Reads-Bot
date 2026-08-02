import asyncio
import logging

from aiogram import Bot

from app.admin.reading.publisher import publish_reading
from app.admin.reading.services import ReadingAdminService
from app.database.session import AsyncSessionLocal


async def reading_scheduler_loop(bot: Bot) -> None:
    while True:
        try:
            async with AsyncSessionLocal() as session:
                due = await ReadingAdminService(session).due()
            for post in due:
                try:
                    await publish_reading(bot, post.id)
                except Exception:
                    logging.exception("تعذر نشر القراءة المجدولة #%s", post.id)
        except asyncio.CancelledError:
            raise
        except Exception:
            logging.exception("خطأ في مجدول القراءات")
        await asyncio.sleep(30)
