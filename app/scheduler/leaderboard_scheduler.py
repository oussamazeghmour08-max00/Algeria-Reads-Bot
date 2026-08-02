from __future__ import annotations

import asyncio
import logging
from datetime import date, timedelta

from aiogram import Bot

from app.core.config import settings
from app.database.session import AsyncSessionLocal
from app.services.leaderboard_publisher_service import (
    LeaderboardPublisherService,
    PublicationPeriod,
)
from app.utils.time import get_now

logger = logging.getLogger(__name__)


class LeaderboardScheduler:
    """Minute-level scheduler for completed daily, weekly and monthly rankings."""

    def __init__(self, bot: Bot) -> None:
        self.bot = bot
        self._stopping = asyncio.Event()

    def stop(self) -> None:
        self._stopping.set()

    async def run(self) -> None:
        logger.info("Leaderboard scheduler started")
        while not self._stopping.is_set():
            try:
                await self.run_pending()
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Leaderboard scheduler iteration failed")

            try:
                await asyncio.wait_for(self._stopping.wait(), timeout=30)
            except asyncio.TimeoutError:
                pass

    async def run_pending(self) -> None:
        now = get_now()
        today = now.date()
        publications: list[PublicationPeriod] = []

        # Publish yesterday's final results shortly after midnight.
        if (now.hour, now.minute) >= (
            settings.daily_winners_hour,
            settings.daily_winners_minute,
        ):
            publications.append(PublicationPeriod("daily", today - timedelta(days=1)))

        # Friday publishes the previous completed Friday-Thursday week.
        if now.weekday() == settings.weekly_winners_weekday and (now.hour, now.minute) >= (
            settings.weekly_winners_hour,
            settings.weekly_winners_minute,
        ):
            publications.append(PublicationPeriod("weekly", today - timedelta(days=1)))

        # First day of the month publishes the previous completed month.
        if today.day == 1 and (now.hour, now.minute) >= (
            settings.monthly_winners_hour,
            settings.monthly_winners_minute,
        ):
            publications.append(PublicationPeriod("monthly", today - timedelta(days=1)))

        if not publications:
            return

        async with AsyncSessionLocal() as session:
            service = LeaderboardPublisherService(session)
            for publication in publications:
                try:
                    message_id = await service.publish(
                        bot=self.bot,
                        chat_id=settings.leaderboard_chat_id,
                        publication=publication,
                    )
                    if message_id is not None:
                        logger.info(
                            "Published %s leaderboard message %s",
                            publication.period,
                            message_id,
                        )
                except Exception:
                    await session.rollback()
                    logger.exception(
                        "Failed to publish %s leaderboard",
                        publication.period,
                    )
