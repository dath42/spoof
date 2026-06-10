from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import StatusesEnum, TransportationTypesEnum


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
