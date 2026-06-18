from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_counterparties.sorting_enum import CounterpartiesSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetCounterpartiesQuery(Query):
    search_str: str | None
    inn: str | None
    kpp: str | None
    pagination: PageSizePagination
    sort_fields: tuple[CounterpartiesSortingEnum, ...] | None = None
