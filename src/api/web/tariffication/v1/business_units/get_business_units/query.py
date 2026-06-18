from pydantic import Field

from src.api.web.tariffication.application.actions.get_business_units.query import GetBusinessUnitsQuery
from src.api.web.tariffication.application.actions.get_business_units.sorting_enum import (
    BusinessUnitsSortingEnum,
)
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetBusinessUnitsInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию',
        json_schema_extra={'example': 'Строй'},
        min_length=3,
    )
    sort_fields: list[BusinessUnitsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={
            'example': [BusinessUnitsSortingEnum.NAME],
        },
    )

    def to_query(self) -> GetBusinessUnitsQuery:
        return GetBusinessUnitsQuery(
            parent_id=self.parent_id,
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
