from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_divisions.sorting_enum import DivisionsSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetDivisionsQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[DivisionsSortingEnum, ...] | None = None
