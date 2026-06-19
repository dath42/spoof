from dataclasses import asdict
from datetime import datetime
from decimal import Decimal
from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.domain_event import (
    DeliveryRateUpdatedDomainEvent,
)
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


class DirectionCostSchema(BaseSchema):
    region_guid: UUID | None
    railway_station_guid: UUID | None
    vehicle_type_guids: list[UUID]
    product_group_guids: list[UUID]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: GrossWeightTypesEnum
    search_time: Decimal
    delivery_time: Decimal


class DeliveryRateSchema(BaseSchema):
    guid: UUID
    status: StatusesEnum
    transportation_type: TransportationTypesEnum
    period_start_at: datetime
    period_end_at: datetime | None
    delivery_rule: DeliveryRulesEnum
    time_control_type: TimeControlTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    comment: str | None
    responsible_person_guid: UUID
    region_guids: list[UUID]
    railway_station_guids: list[UUID]
    direction_costs: list[DirectionCostSchema]


class DeliveryRateUpdatedOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: DeliveryRateUpdatedDomainEvent) -> Self:
        return cls(data=DeliveryRateSchema(**asdict(event)))
