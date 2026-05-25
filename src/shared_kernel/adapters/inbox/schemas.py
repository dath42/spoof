from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any
from uuid import UUID

from pydantic import ValidationError

from src.shared_kernel.adapters.inbox.exceptions import InvalidInboxEventPayload
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.command import Command
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum


class InboxRMQMessage(BaseSchema):
    """Тело сообщения RabbitMQ"""

    event_id: UUID
    event: str
    event_version: int | None
    event_type: InboxOutboxEventTypesEnum
    source: str
    payload: dict[str, Any]
    correlation_id: UUID
    trace_id: UUID | None


class AbstractInboxEventPayloadSchema(BaseSchema, ABC):
    """Схема полезной нагрузки InboxEvent"""

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> AbstractInboxEventPayloadSchema:
        try:
            return cls.model_validate(payload)
        except ValidationError as exc:
            raise InvalidInboxEventPayload(f'Невалидный payload для схемы {cls.__name__}') from exc

    @abstractmethod
    def to_command(self) -> Command:
        raise NotImplementedError
