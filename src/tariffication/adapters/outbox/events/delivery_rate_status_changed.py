from __future__ import annotations

from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.delivery_rate.services.change_status.domain_event import (
    DeliveryRateStatusChangedDomainEvent,
)
from src.tariffication.domain.enums import StatusesEnum


class DeliveryRateStatusChangedSchema(BaseSchema):
    guid: UUID
    status: StatusesEnum


class DeliveryRateStatusChangedOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateStatusChangedSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: DeliveryRateStatusChangedDomainEvent,
    ) -> Self:
        return cls(data=DeliveryRateStatusChangedSchema(guid=event.guid, status=event.status))
