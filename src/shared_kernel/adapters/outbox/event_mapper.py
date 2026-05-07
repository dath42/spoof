from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.domain.event import DomainEvent


class EventMapper:
    def __init__(self):
        self._map: dict[type[DomainEvent], list[type[OutboxEventSchema]]] = {}

    def register_event(self, event: type[DomainEvent], schemas: list[type[OutboxEventSchema]]):
        self._map.update({event: schemas})

    def get_event_schemas(self, event: type[DomainEvent]) -> list[type[OutboxEventSchema]]:
        return self._map.get(event, [])
