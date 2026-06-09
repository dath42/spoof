from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.users.domain.events.user_token_refreshed import UserTokenRefreshedDomainEvent


class UserTokenRefreshedSchema(BaseSchema):
    email: str
    user_id: int


class UserTokenRefreshedOutboxEventSchema(OutboxEventSchema):
    data: UserTokenRefreshedSchema

    @classmethod
    def from_event(cls, event: UserTokenRefreshedDomainEvent) -> UserTokenRefreshedOutboxEventSchema:
        return cls(
            data=UserTokenRefreshedSchema(email=event.email, user_id=event.user_id),
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )
