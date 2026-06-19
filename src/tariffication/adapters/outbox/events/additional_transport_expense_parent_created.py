from __future__ import annotations

import datetime as dt
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.additional_transport_expenses.services.create_parent.domain_event import (
    AdditionalTransportExpenseParentCreatedDomainEvent,
)


class AdditionalTransportExpenseParentSchema(BaseSchema):
    id: int
    guid: UUID
    created_at: dt.datetime
    updated_at: dt.datetime
    name: str
    parent_id: int | None
    nested_depth: int


class AdditionalTransportExpenseParentCreatedOutboxEventSchema(OutboxEventSchema):
    data: AdditionalTransportExpenseParentSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: AdditionalTransportExpenseParentCreatedDomainEvent,
    ) -> AdditionalTransportExpenseParentCreatedOutboxEventSchema:
        return cls(
            data=AdditionalTransportExpenseParentSchema(
                id=event.id,
                guid=event.guid,
                created_at=event.created_at,
                updated_at=event.updated_at,
                name=event.name,
                parent_id=event.parent_id,
                nested_depth=event.nested_depth,
            ),
        )
