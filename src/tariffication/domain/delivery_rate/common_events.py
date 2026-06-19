import datetime as dt
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


@dataclass(frozen=True)
class DirectionCostDomainEventDTO:
    region_guid: UUID | None
    railway_station_guid: UUID | None
    vehicle_type_guids: tuple[UUID, ...]
    product_group_guids: tuple[UUID, ...]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: GrossWeightTypesEnum
    search_time: Decimal
    delivery_time: Decimal


@dataclass(frozen=True)
class DeliveryRateDomainEventDTO:
    guid: UUID
    status: StatusesEnum
    transportation_type: TransportationTypesEnum
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    delivery_rule: DeliveryRulesEnum
    time_control_type: TimeControlTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    comment: str | None
    responsible_person_guid: UUID
    region_guids: tuple[UUID, ...]
    railway_station_guids: tuple[UUID, ...]
    direction_costs: tuple[DirectionCostDomainEventDTO, ...]
