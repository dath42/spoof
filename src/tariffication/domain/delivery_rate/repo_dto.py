import datetime as dt
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


@dataclass(frozen=True)
class DirectionCostRepoOutputDTO:
    id: int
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
class DeliveryRateRepoOutput(RepoOutput):
    id: int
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
    direction_costs: tuple[DirectionCostRepoOutputDTO, ...]


@dataclass(frozen=True)
class DirectionCostRepoDTO:
    region_id: int | None
    railway_station_id: int | None
    vehicle_type_ids: tuple[int, ...]
    product_group_ids: tuple[int, ...]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: GrossWeightTypesEnum
    search_time: Decimal
    delivery_time: Decimal


@dataclass(frozen=True)
class CreateDeliveryRateRepoInput(RepoInput):
    user_id: int
    railway_station_ids: tuple[int, ...]
    region_ids: tuple[int, ...]
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    time_control_type: TimeControlTypesEnum
    delivery_rule: DeliveryRulesEnum
    transportation_type: TransportationTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    direction_costs: tuple[DirectionCostRepoDTO, ...]
    comment: str | None


@dataclass(frozen=True)
class UpdateDeliveryRateRepoInput(RepoInput):
    id: int
    railway_station_ids: tuple[int, ...]
    region_ids: tuple[int, ...]
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    time_control_type: TimeControlTypesEnum
    delivery_rule: DeliveryRulesEnum
    transportation_type: TransportationTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    direction_costs: tuple[DirectionCostRepoDTO, ...]
    comment: str | None


@dataclass(frozen=True)
class ChangeDeliveryRateStatusRepoInput(RepoInput):
    id: int
    status: StatusesEnum


@dataclass(frozen=True)
class ChangeDeliveryRateStatusRepoOutput(RepoOutput):
    id: int
    guid: UUID
    status: StatusesEnum


@dataclass(frozen=True)
class ExpireDeliveryRateRepoOutput(RepoOutput):
    id: int
    guid: UUID
