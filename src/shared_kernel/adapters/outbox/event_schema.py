from __future__ import annotations

from abc import ABC, abstractmethod

from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.shared_kernel.domain.event import DomainEvent


class OutboxEventSchema(BaseSchema, ABC):
    data: BaseSchema
    routing_key: str
    version: int | None = None
    event_type: InboxOutboxEventTypesEnum

    @classmethod
    @abstractmethod
    def from_event(cls, event: DomainEvent) -> OutboxEventSchema:
        pass
