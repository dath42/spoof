from dataclasses import dataclass

from src.shared_kernel.adapters.enums import SortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


class NomenclatureSortingEnum(SortingEnum):
    ID = 'ID'
    NAME = 'NAME'
    CODE = 'CODE'


@dataclass(frozen=True)
class GetNomenclaturesQuery(Query):
    search_str: str | None
    parent_id: int | None
    pagination: PageSizePagination
    sort_fields: list[NomenclatureSortingEnum] | None
