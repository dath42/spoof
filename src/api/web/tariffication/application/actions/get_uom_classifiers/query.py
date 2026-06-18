from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_uom_classifiers.sorting_enum import UomClassifiersSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetUomClassifiersQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[UomClassifiersSortingEnum, ...] | None = None
