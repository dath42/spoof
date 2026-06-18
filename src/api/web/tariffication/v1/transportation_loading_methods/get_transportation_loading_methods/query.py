from pydantic import Field

from src.api.web.tariffication.application.actions.get_transportation_loading_methods.query import (
    GetTransportationLoadingMethodsQuery,
)
from src.api.web.tariffication.application.actions.get_transportation_loading_methods.sorting_enum import (
    TransportationLoadingMethodsSortingEnum,
)
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetTransportationLoadingMethodsInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию',
        json_schema_extra={'example': 'Верх'},
        min_length=3,
    )
    sort_fields: list[TransportationLoadingMethodsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={
            'example': [TransportationLoadingMethodsSortingEnum.NAME],
        },
    )

    def to_query(self) -> GetTransportationLoadingMethodsQuery:
        return GetTransportationLoadingMethodsQuery(
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
