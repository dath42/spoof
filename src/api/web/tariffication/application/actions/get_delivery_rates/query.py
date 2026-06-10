from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_delivery_rates.sorting_enum import DeliveryRateSortingEnum
from src.api.web.tariffication.application.repo_dto.delivery_rates import GetDeliveryRatesRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query
from src.shared_kernel.domain.finance.currency import CurrencyEnum
from src.tariffication.domain.enums import StatusesEnum, TransportationTypesEnum


@dataclass(frozen=True)
class GetDeliveryRatesQuery(Query):
    pagination: PageSizePagination
    date: dt.date | None = None
    transportation_type: TransportationTypesEnum | None = None
    responsible_person_id: int | None = None
    currency: CurrencyEnum | None = None
    loading_region_id: int | None = None
    loading_railway_station_id: int | None = None
    status: StatusesEnum | None = None
    search_str: str | None = None
    sort_fields: list[DeliveryRateSortingEnum] | None = None

    def to_repo_input(self) -> GetDeliveryRatesRepoInput:
        normalized_search_str = self.search_str.strip() if self.search_str else None
        return GetDeliveryRatesRepoInput(
            pagination=self.pagination,
            date=self.date,
            transportation_type=self.transportation_type,
            responsible_person_id=self.responsible_person_id,
            currency=self.currency,
            loading_region_id=self.loading_region_id,
            loading_railway_station_id=self.loading_railway_station_id,
            status=self.status,
            search_str=normalized_search_str,
            sort_fields=tuple(self.sort_fields) if self.sort_fields else None,
        )
