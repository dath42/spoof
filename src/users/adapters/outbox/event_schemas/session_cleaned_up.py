from __future__ import annotations

from typing import Self

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.users.domain.events.session_cleaned_up import SessionCleanedUpDomainEvent


class SessionCleanedUpSchema(BaseSchema):
    session_id: int


class SessionCleanedUpOutboxEventSchema(OutboxEventSchema):
    data: SessionCleanedUpSchema

    @classmethod
    def from_event(cls, event: SessionCleanedUpDomainEvent) -> Self:
        return cls(
            data=SessionCleanedUpSchema(session_id=event.session_id),
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )
