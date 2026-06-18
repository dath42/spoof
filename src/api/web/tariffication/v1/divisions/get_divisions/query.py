from pydantic import Field

from src.api.web.tariffication.application.actions.get_divisions.query import GetDivisionsQuery
from src.api.web.tariffication.application.actions.get_divisions.sorting_enum import DivisionsSortingEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetDivisionsInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию, ОКС и региону продаж',
        json_schema_extra={'example': 'цент'},
        min_length=3,
    )
    sort_fields: list[DivisionsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={
            'example': [DivisionsSortingEnum.NAME, DivisionsSortingEnum.OKS, DivisionsSortingEnum.SALES_REGION]
        },
    )

    def to_query(self) -> GetDivisionsQuery:
        return GetDivisionsQuery(
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
