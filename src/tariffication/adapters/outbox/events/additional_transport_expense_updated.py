from __future__ import annotations

from datetime import datetime
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.additional_transport_expenses.services.update.domain_event import (
    AdditionalTransportExpenseUpdatedDomainEvent,
)
from src.tariffication.domain.enums import VehicleTypesEnum


class AdditionalTransportExpenseSchema(BaseSchema):
    id: int
    created_at: datetime
    updated_at: datetime
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool
    guid: UUID
    vehicle_type: VehicleTypesEnum


class AdditionalTransportExpenseUpdatedOutboxEventSchema(OutboxEventSchema):
    data: AdditionalTransportExpenseSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: AdditionalTransportExpenseUpdatedDomainEvent,
    ) -> AdditionalTransportExpenseUpdatedOutboxEventSchema:
        return cls(
            data=AdditionalTransportExpenseSchema(
                id=event.id,
                created_at=event.created_at,
                updated_at=event.updated_at,
                name=event.name,
                parent_id=event.parent_id,
                nomenclature_id=event.nomenclature_id,
                is_delivery_rate=event.is_delivery_rate,
                is_external=event.is_external,
                is_archived=event.is_archived,
                guid=event.guid,
                vehicle_type=event.vehicle_type,
            ),
        )
