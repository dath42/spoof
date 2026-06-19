from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from decimal import Decimal

from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.api.web.tariffication.common_enums import LoadingPlaceTypesEnum
from src.shared_kernel.application.dto import PeriodDTO
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput
from src.shared_kernel.domain.enums import VATEnum
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    GrossWeightTypesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
)


@dataclass(frozen=True)
class ResponsiblePersonRepoOutputDTO:
    id: int
    full_name: str
    division: str | None


@dataclass(frozen=True)
class DeliveryRateRepoOutputDTO:
    id: int
    status: StatusesEnum
    created_at: dt.datetime
    transportation_type: TransportationTypesEnum
    loading_places: str
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    currency: CurrencyEnum
    comment: str | None
    responsible_person: ResponsiblePersonRepoOutputDTO
    loading_region_ids: tuple[int, ...] = ()
    loading_railway_station_ids: tuple[int, ...] = ()


@dataclass(frozen=True)
class GetDeliveryRatesRepoInput(RepoInput):
    pagination: PageSizePagination
    date: dt.date | None = None
    transportation_type: TransportationTypesEnum | None = None
    responsible_person_id: int | None = None
    currency: CurrencyEnum | None = None
    loading_region_id: int | None = None
    loading_railway_station_id: int | None = None
    status: StatusesEnum | None = None
    search_str: str | None = None
    sort_fields: tuple[DeliveryRateSortingEnum, ...] | None = None


@dataclass(frozen=True)
class GetDeliveryRatesRepoOutput(RepoOutput):
    delivery_rates: tuple[DeliveryRateRepoOutputDTO, ...]
    total_count: int


@dataclass(frozen=True)
class GetDeliveryRateRepoInput(RepoInput):
    id: int


@dataclass(frozen=True)
class LoadingPlaceRepoOutputDTO:
    id: int
    name: str
    type: LoadingPlaceTypesEnum


@dataclass(frozen=True)
class DirectionCostProductGroupRepoOutputDTO:
    id: int
    name: str


@dataclass(frozen=True)
class DirectionCostVehicleTypeRepoOutputDTO:
    id: int
    name: str


@dataclass(frozen=True)
class DirectionCostRepoOutputDTO:
    id: int
    loading_place: LoadingPlaceRepoOutputDTO
    region: str
    product_groups: tuple[DirectionCostProductGroupRepoOutputDTO, ...]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: GrossWeightTypesEnum
    search_time: Decimal
    delivery_time: Decimal
    vehicle_types: tuple[DirectionCostVehicleTypeRepoOutputDTO, ...]


@dataclass(frozen=True)
class GetDeliveryRateRepoOutput(RepoOutput):
    id: int
    loading_places: tuple[LoadingPlaceRepoOutputDTO, ...]
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    time_control_type: TimeControlTypesEnum
    delivery_rule: DeliveryRulesEnum
    transportation_type: TransportationTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    comment: str | None
    direction_costs: tuple[DirectionCostRepoOutputDTO, ...]
    responsible_person: ResponsiblePersonRepoOutputDTO


@dataclass(frozen=True)
class SuggestDirectionCostsRepoInput(RepoInput):
    period: PeriodDTO
    loading_region_ids: tuple[int, ...] = ()
    loading_railway_station_ids: tuple[int, ...] = ()
    vehicle_type_id: int | None = None
    product_group_id: int | None = None


@dataclass(frozen=True)
class SuggestDirectionCostsRepoOutput(RepoOutput):
    direction_costs: tuple[DirectionCostRepoOutputDTO, ...]
