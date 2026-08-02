from __future__ import annotations

from typing import Any

from app.services.telegram_service import TelegramService


async def safe_callback_answer(
    callback: Any,
    text: str | None = None,
    *,
    show_alert: bool = False,
) -> bool:
    return await TelegramService.safe_answer(callback, text, show_alert=show_alert)


async def safe_edit_text(message: Any, text: str, *, reply_markup: Any = None) -> bool:
    return await TelegramService.safe_edit(message, text, reply_markup=reply_markup)


async def safe_delete_message(message: Any) -> bool:
    return await TelegramService.safe_delete(message)


async def safe_send_message(target: Any, text: str, **kwargs: Any) -> Any | None:
    return await TelegramService.safe_send(target, text, **kwargs)


async def safe_send_photo(target: Any, photo: Any, **kwargs: Any) -> Any | None:
    return await TelegramService.safe_photo(target, photo, **kwargs)
