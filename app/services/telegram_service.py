from __future__ import annotations

import logging
from typing import Any

from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

logger = logging.getLogger(__name__)

_CALLBACK_IGNORED = (
    "query is too old",
    "response timeout expired",
    "query id is invalid",
)
_EDIT_IGNORED = (
    "message is not modified",
    "message to edit not found",
)


class TelegramService:
    """Centralized safe wrappers for common Telegram operations."""

    @staticmethod
    async def safe_answer(callback: Any, text: str | None = None, *, show_alert: bool = False) -> bool:
        try:
            await callback.answer(text=text, show_alert=show_alert)
            return True
        except TelegramBadRequest as error:
            if any(part in str(error).lower() for part in _CALLBACK_IGNORED):
                logger.debug("Ignored stale Telegram callback: %s", error)
                return False
            raise

    @staticmethod
    async def safe_edit(message: Any, text: str, *, reply_markup: Any = None) -> bool:
        try:
            await message.edit_text(text, reply_markup=reply_markup)
            return True
        except TelegramBadRequest as error:
            if any(part in str(error).lower() for part in _EDIT_IGNORED):
                logger.debug("Ignored harmless Telegram edit error: %s", error)
                return False
            raise

    @staticmethod
    async def safe_delete(message: Any) -> bool:
        try:
            await message.delete()
            return True
        except TelegramBadRequest as error:
            if "message to delete not found" in str(error).lower():
                logger.debug("Ignored missing Telegram message during delete: %s", error)
                return False
            raise

    @staticmethod
    async def safe_send(target: Any, text: str, **kwargs: Any) -> Any | None:
        try:
            return await target.answer(text, **kwargs)
        except TelegramForbiddenError as error:
            logger.info("Telegram send skipped because recipient is unavailable: %s", error)
            return None

    @staticmethod
    async def safe_photo(target: Any, photo: Any, **kwargs: Any) -> Any | None:
        try:
            return await target.answer_photo(photo, **kwargs)
        except TelegramForbiddenError as error:
            logger.info("Telegram photo skipped because recipient is unavailable: %s", error)
            return None


safe_answer = TelegramService.safe_answer
safe_edit = TelegramService.safe_edit
safe_delete = TelegramService.safe_delete
safe_send = TelegramService.safe_send
safe_photo = TelegramService.safe_photo

__all__ = [
    "TelegramService",
    "safe_answer",
    "safe_edit",
    "safe_delete",
    "safe_send",
    "safe_photo",
]
