from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID

from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum


class InboxRmqEnvelope(BaseSchema):
    """Тело сообщения RabbitMQ: метаданные события и полезная нагрузка для доменной схемы."""

    event: str
    event_version: int
    event_type: InboxOutboxEventTypesEnum
    source: str
    payload: dict[str, Any]
    correlation_id: UUID
    trace_id: UUID | None
    event_id: UUID


class AbstractInboxSubscriberSchema(BaseSchema, ABC):
    """Доменная схема полезной нагрузки inbox-сообщения после model_validate(payload)."""

    @abstractmethod
    def to_command(self) -> Command:
        raise NotImplementedError
