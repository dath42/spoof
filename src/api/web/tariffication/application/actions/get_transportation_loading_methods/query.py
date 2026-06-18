from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_transportation_loading_methods.sorting_enum import (
    TransportationLoadingMethodsSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetTransportationLoadingMethodsQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[TransportationLoadingMethodsSortingEnum, ...] | None = None
