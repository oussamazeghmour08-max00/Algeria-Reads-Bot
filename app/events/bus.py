from __future__ import annotations

from collections import defaultdict
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from app.events.types import DomainEvent

E = TypeVar("E", bound=DomainEvent)
EventHandler = Callable[[Any], Awaitable[None]]


class EventBus:
    """Minimal in-process async event bus; safe to replace with a queue later."""

    def __init__(self) -> None:
        self._handlers: dict[type[DomainEvent], list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_type: type[E], handler: Callable[[E], Awaitable[None]]) -> None:
        self._handlers[event_type].append(handler)  # type: ignore[arg-type]

    async def publish(self, event: DomainEvent) -> None:
        for handler in tuple(self._handlers.get(type(event), ())):
            await handler(event)
