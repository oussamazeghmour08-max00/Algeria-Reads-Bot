from aiogram.types import CallbackQuery


class NotificationService:
    """Centralised temporary callback notifications.

    These notifications are never posted as chat messages. They are visible
    only to the user who pressed the inline button and disappear automatically.
    """

    MAX_LENGTH = 200

    @classmethod
    def _clean(cls, text: str) -> str:
        compact = " ".join(text.split())
        if len(compact) <= cls.MAX_LENGTH:
            return compact
        return compact[: cls.MAX_LENGTH - 1].rstrip() + "…"

    @classmethod
    async def send(cls, callback: CallbackQuery, text: str) -> None:
        await callback.answer(
            text=cls._clean(text),
            show_alert=False,
        )

    @classmethod
    async def success(cls, callback: CallbackQuery, text: str) -> None:
        await cls.send(callback, f"✅ {text}")

    @classmethod
    async def warning(cls, callback: CallbackQuery, text: str) -> None:
        await cls.send(callback, f"⚠️ {text}")

    @classmethod
    async def info(cls, callback: CallbackQuery, text: str) -> None:
        await cls.send(callback, f"ℹ️ {text}")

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
    ) -> None:
        status = "سُجلت القراءة المتأخرة" if is_late else "سُجلت قراءة اليوم"
        parts = [
            f"✅ {status}",
            f"🏆 +{max(int(xp_earned), 0)} XP",
            f"🔥 السلسلة: {max(int(current_streak), 0)} يومًا",
        ]

        if level_up and new_level is not None:
            parts.append(f"⭐ مستوى جديد: {max(int(new_level), 1)}")

        await cls.send(callback, " | ".join(parts))

    @classmethod
    async def important_event(
        cls,
        callback: CallbackQuery,
        *,
        title: str,
        lines: list[str] | None = None,
    ) -> None:
        """Show an important event as a Telegram alert."""
        parts = [f"🎉 {title}"]
        if lines:
            parts.extend(str(line) for line in lines if str(line).strip())

        await callback.answer(
            text=cls._clean("\n".join(parts)),
            show_alert=True,
        )

    @classmethod
    async def already_completed(cls, callback: CallbackQuery) -> None:
        await cls.info(callback, "سبق تسجيل قراءة هذا اليوم")

    @classmethod
    async def acknowledgement(cls, callback: CallbackQuery) -> None:
        await callback.answer()