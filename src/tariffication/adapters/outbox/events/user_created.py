from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.user.services.create_user.domain_event import UserCreatedDomainEvent


class UserCreatedSchema(BaseSchema):
    email: str
    responsible_person_guid: UUID


class UserCreatedOutboxEventSchema(OutboxEventSchema):
    data: UserCreatedSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: UserCreatedDomainEvent,
    ) -> Self:
        return cls(data=UserCreatedSchema(email=event.email, responsible_person_guid=event.responsible_person_guid))
