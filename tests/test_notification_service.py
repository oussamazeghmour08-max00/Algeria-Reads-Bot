from unittest.mock import AsyncMock

import pytest

pytest.importorskip("aiogram")

from app.services.notification_service import NotificationService


@pytest.mark.asyncio
async def test_important_event_is_supported() -> None:
    callback = AsyncMock()
    callback.answer = AsyncMock()

    result = await NotificationService.important_event(
        callback,
        title="رائع!",
        lines=["أكملت جميع الأيام", "+10 XP"],
    )

    assert result is True
    callback.answer.assert_awaited_once()
    kwargs = callback.answer.await_args.kwargs
    assert "رائع" in kwargs["text"]
    assert kwargs["show_alert"] is True
