from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_oks.sorting_enum import OksSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetOksQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[OksSortingEnum, ...] | None = None
