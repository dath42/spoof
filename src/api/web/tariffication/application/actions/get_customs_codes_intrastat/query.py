from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_customs_codes_intrastat.sorting_enum import (
    CustomsCodesIntrastatSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetCustomsCodesIntrastatQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[CustomsCodesIntrastatSortingEnum, ...] | None = None
