from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.users.domain.events.user_logged_in import UserLoggedInDomainEvent


class UserLoggedInSchema(BaseSchema):
    email: str
    user_id: int


class UserLoggedInOutboxEventSchema(OutboxEventSchema):
    data: UserLoggedInSchema

    @classmethod
    def from_event(cls, event: UserLoggedInDomainEvent) -> UserLoggedInOutboxEventSchema:
        return cls(
            data=UserLoggedInSchema(email=event.email, user_id=event.user_id),
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )
