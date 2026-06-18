from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_country_classifiers.sorting_enum import (
    CountryClassifiersSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetCountryClassifiersQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[CountryClassifiersSortingEnum, ...] | None = None
