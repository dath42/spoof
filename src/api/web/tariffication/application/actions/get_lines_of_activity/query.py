from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_lines_of_activity.sorting_enum import (
    LinesOfActivitySortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetLinesOfActivityQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[LinesOfActivitySortingEnum, ...] | None = None
