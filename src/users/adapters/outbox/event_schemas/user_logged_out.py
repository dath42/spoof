from __future__ import annotations

from typing import Self

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.users.domain.events.user_logged_out import UserLoggedOutDomainEvent


class UserLoggedOutSchema(BaseSchema):
    session_id: int
    user_id: int


class UserLoggedOutOutboxEventSchema(OutboxEventSchema):
    data: UserLoggedOutSchema

    @classmethod
    def from_event(cls, event: UserLoggedOutDomainEvent) -> Self:
        return cls(
            data=UserLoggedOutSchema(session_id=event.session_id, user_id=event.user_id),
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )
