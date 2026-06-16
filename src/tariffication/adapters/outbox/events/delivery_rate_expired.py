from __future__ import annotations

from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.domain_event import (
    DeliveryRateExpiredDomainEvent,
)


class DeliveryRateExpiredSchema(BaseSchema):
    guid: UUID


class DeliveryRateExpiredOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateExpiredSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: DeliveryRateExpiredDomainEvent,
    ) -> Self:
        return cls(data=DeliveryRateExpiredSchema(guid=event.guid))
