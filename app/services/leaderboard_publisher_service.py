from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date
from html import escape
from pathlib import Path

from aiogram import Bot
from aiogram.types import FSInputFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ui.text import isolate_bidi

from app.models.leaderboard_publication import LeaderboardPublication
from app.models.winner_award import WinnerAward
from app.services.analytics_service import AnalyticsService, LeaderboardEntry, Period
from app.services.leaderboard_card_service import LeaderboardCardService

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class PublicationPeriod:
    period: Period
    anchor_date: date


class LeaderboardPublisherService:
    PERIOD_LABELS: dict[Period, str] = {
        "daily": "اليوم",
        "weekly": "الأسبوع",
        "monthly": "الشهر",
    }
    MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.analytics = AnalyticsService(session)
        self.cards = LeaderboardCardService()

    async def was_published(self, publication: PublicationPeriod) -> bool:
        start, end = self.analytics.period_range(publication.period, publication.anchor_date)
        row = await self.session.scalar(
            select(LeaderboardPublication.id).where(
                LeaderboardPublication.period == publication.period,
                LeaderboardPublication.period_start == start,
                LeaderboardPublication.period_end == end,
            )
        )
        return row is not None

    async def publish(
        self,
        *,
        bot: Bot,
        chat_id: int,
        publication: PublicationPeriod,
        force: bool = False,
    ) -> int | None:
        start, end = self.analytics.period_range(publication.period, publication.anchor_date)
        if not force and await self.was_published(publication):
            return None

        entries = await self.analytics.get_leaderboard(
            period=publication.period,
            today=publication.anchor_date,
            limit=10,
        )
        winners = [entry for entry in entries if entry.score > 0]
        text = self._format_message(
            period=publication.period,
            start=start,
            end=end,
            entries=winners,
        )

        message = None
        card_path: Path | None = None
        try:
            card_path = self.cards.render(
                period=publication.period,
                start=start,
                end=end,
                entries=winners,
            )
            message = await bot.send_photo(
                chat_id=chat_id,
                photo=FSInputFile(card_path),
                caption=text,
            )
        except Exception:
            logger.exception("Leaderboard card failed; publishing text fallback")
            message = await bot.send_message(
                chat_id=chat_id,
                text=text,
                disable_web_page_preview=True,
            )
        finally:
            if card_path is not None:
                card_path.unlink(missing_ok=True)

        if not force:
            self.session.add(
                LeaderboardPublication(
                    period=publication.period,
                    period_start=start,
                    period_end=end,
                    chat_id=chat_id,
                    message_id=message.message_id,
                )
            )
            for entry in winners:
                self.session.add(
                    WinnerAward(
                        user_id=entry.user_id,
                        period=publication.period,
                        position=entry.position,
                        period_start=start,
                        period_end=end,
                    )
                )
            await self.session.commit()
        return message.message_id

    def _format_message(
        self,
        *,
        period: Period,
        start: date,
        end: date,
        entries: list[LeaderboardEntry],
    ) -> str:
        label = self.PERIOD_LABELS[period]
        range_text = start.strftime("%Y-%m-%d") if period == "daily" else f"{start:%Y-%m-%d} ← {end:%Y-%m-%d}"
        lines = [
            f"🏆 <b>أفضل 10 قرّاء خلال {label}</b>",
            f"🗓 <code>{range_text}</code>",
            "",
        ]
        if not entries:
            lines.append("لم تُسجّل قراءات مؤهلة خلال هذه الفترة.")
            return "\n".join(lines)

        for entry in entries:
            icon = self.MEDALS.get(entry.position, f"{entry.position}.")
            name = escape(isolate_bidi(entry.full_name), quote=False)
            lines.append(
                f"{icon} <b>{name}</b> — ⭐ {entry.xp} XP · 📖 {entry.pages} · ✅ {entry.readings}"
            )

        lines.extend([
            "",
            "🎉 مبارك للفائزين! بدأت منافسة جديدة الآن، فهل يكون اسمك في القائمة القادمة؟",
            "#الجزائر_تقرأ #تحدي_القراءة",
        ])
        return "\n".join(lines)
