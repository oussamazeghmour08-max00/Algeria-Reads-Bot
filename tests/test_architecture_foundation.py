from __future__ import annotations

import asyncio
from dataclasses import dataclass

from app.core.feature_flags import FeatureFlags
from app.core.result import Result
from app.events import DomainEvent, EventBus
from app.i18n import Translator
from app.ui.components import format_duration, progress_bar
from app.ui.tokens import Icons


def test_result_object() -> None:
    assert Result.ok(3).is_success
    assert Result.fail("x", error_code="E").error_code == "E"


def test_reusable_ui_components() -> None:
    assert progress_bar(5, 10) == "█████░░░░░"
    assert format_duration(3661) == "01:01:01"
    assert Icons.BOOK == "📖"


def test_translator_formats_values() -> None:
    translator = Translator(messages={"welcome": "مرحبًا {name}"})
    assert translator("welcome", name="أسامة") == "مرحبًا أسامة"


def test_feature_flags_are_explicit() -> None:
    assert FeatureFlags().automation_engine is False


def test_event_bus_publishes_to_subscribers() -> None:
    @dataclass(frozen=True, slots=True, kw_only=True)
    class ExampleEvent(DomainEvent):
        value: int

    received: list[int] = []

    async def handler(event: ExampleEvent) -> None:
        received.append(event.value)

    async def scenario() -> None:
        bus = EventBus()
        bus.subscribe(ExampleEvent, handler)
        await bus.publish(ExampleEvent(value=7))

    asyncio.run(scenario())
    assert received == [7]
