from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.users.domain.events.permissions_actualized import PermissionsActualizedDomainEvent


class PermissionsActualizedSchema(BaseSchema):
    pass


class PermissionsActualizedOutboxEventSchema(OutboxEventSchema):
    data: PermissionsActualizedSchema

    @classmethod
    def from_event(cls, event: PermissionsActualizedDomainEvent) -> PermissionsActualizedOutboxEventSchema:
        return cls(
            data=PermissionsActualizedSchema(),
            event_type=InboxOutboxEventTypesEnum.DOMAIN,
        )
