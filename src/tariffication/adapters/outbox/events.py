from __future__ import annotations

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.domain_event import (
    DeliveryRateCreatedDomainEvent,
)


class DeliveryRateCreatedSchema(BaseSchema):
    id: int


class DeliveryRateCreatedOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateCreatedSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: DeliveryRateCreatedDomainEvent) -> DeliveryRateCreatedOutboxEventSchema:
        return cls(data=DeliveryRateCreatedSchema(id=event.id))
