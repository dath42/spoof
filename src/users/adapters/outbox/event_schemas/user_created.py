from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.users.domain.events.user_created import UserCreatedDomainEvent


class UserCreatedSchema(BaseSchema):
    email: str
    user_id: int


class UserCreatedOutboxEventSchema(OutboxEventSchema):
    data: UserCreatedSchema

    @classmethod
    def from_event(cls, event: UserCreatedDomainEvent) -> UserCreatedOutboxEventSchema:
        return cls(
            data=UserCreatedSchema(email=event.email, user_id=event.user_id),
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )
