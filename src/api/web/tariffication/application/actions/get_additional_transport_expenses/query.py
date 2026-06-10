from dataclasses import dataclass

from src.shared_kernel.adapters.enums import SortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


class AdditionalTransportExpensesSortingEnum(SortingEnum):
    ID = 'ID'
    NAME = 'NAME'
    CODE = 'CODE'
    IS_DELIVERY_RATE = 'IS_DELIVERY_RATE'


@dataclass(frozen=True)
class GetAdditionalTransportExpensesQuery(Query):
    search_str: str | None
    parent_id: int | None
    is_archived: bool | None
    pagination: PageSizePagination
    sort_fields: list[AdditionalTransportExpensesSortingEnum] | None
