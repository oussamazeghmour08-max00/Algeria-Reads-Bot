from __future__ import annotations

import logging
from collections.abc import Sequence

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery

logger = logging.getLogger(__name__)


class NotificationService:
    """Safe, centralised callback notifications.

    Telegram rejects callback answers after their short validity window. That
    condition is harmless and must never break the business operation that was
    already completed.
    """

    MAX_LENGTH = 200
    EXPIRED_QUERY_MARKERS = (
        "query is too old",
        "response timeout expired",
        "query id is invalid",
    )

    @classmethod
    def _clean(cls, text: str) -> str:
        compact = " ".join(text.split())
        if len(compact) <= cls.MAX_LENGTH:
            return compact
        return compact[: cls.MAX_LENGTH - 1].rstrip() + "…"

    @classmethod
    def _is_expired_query(cls, error: TelegramBadRequest) -> bool:
        message = str(error).lower()
        return any(marker in message for marker in cls.EXPIRED_QUERY_MARKERS)

    @classmethod
    async def send(
        cls,
        callback: CallbackQuery,
        text: str = "",
        *,
        show_alert: bool = False,
    ) -> bool:
        try:
            await callback.answer(
                text=cls._clean(text) if text else None,
                show_alert=show_alert,
            )
            return True
        except TelegramBadRequest as error:
            if cls._is_expired_query(error):
                logger.info("Ignored expired Telegram callback query: %s", error)
                return False
            raise

    @classmethod
    async def success(cls, callback: CallbackQuery, text: str) -> bool:
        return await cls.send(callback, f"✅ {text}")

    @classmethod
    async def warning(cls, callback: CallbackQuery, text: str) -> bool:
        return await cls.send(callback, f"⚠️ {text}", show_alert=True)

    @classmethod
    async def info(cls, callback: CallbackQuery, text: str) -> bool:
        return await cls.send(callback, f"ℹ️ {text}")

    @classmethod
    async def important_event(
        cls,
        callback: CallbackQuery,
        *,
        title: str,
        lines: Sequence[str] | None = None,
    ) -> bool:
        parts = [f"🎉 {title}"]
        if lines:
            parts.extend(str(line) for line in lines if str(line).strip())
        return await cls.send(callback, "\n".join(parts), show_alert=True)

    @classmethod
    async def reading_success(
        cls,
        callback: CallbackQuery,
        *,
        xp_earned: int,
        current_streak: int,
        is_late: bool,
        level_up: bool = False,
        new_level: int | None = None,
    ) -> bool:
        status = "سُجلت القراءة المتأخرة" if is_late else "سُجلت قراءة اليوم"
        parts = [
            f"✅ {status}",
            f"🏆 +{max(int(xp_earned), 0)} XP",
            f"🔥 السلسلة: {max(int(current_streak), 0)} يومًا",
        ]
        if level_up and new_level is not None:
            parts.append(f"⭐ مستوى جديد: {max(int(new_level), 1)}")
        return await cls.send(callback, " | ".join(parts))

    @classmethod
    async def already_completed(cls, callback: CallbackQuery) -> bool:
        return await cls.info(callback, "سبق تسجيل قراءة هذا اليوم")

    @classmethod
    async def acknowledgement(cls, callback: CallbackQuery) -> bool:
        return await cls.send(callback)
