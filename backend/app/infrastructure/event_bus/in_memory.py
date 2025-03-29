from __future__ import annotations

from app.domain.events import DomainEvent
from app.domain.ports import EventBus


class InMemoryEventBus(EventBus):
    def __init__(self) -> None:
        self._events: list[DomainEvent] = []

    def publish(self, event: DomainEvent) -> None:
        self._events.append(event)

    def list_events(self) -> list[DomainEvent]:
        return self._events.copy()
