from pydantic import Field

from src.api.web.tariffication.application.actions.get_lines_of_activity.query import GetLinesOfActivityQuery
from src.api.web.tariffication.application.actions.get_lines_of_activity.sorting_enum import (
    LinesOfActivitySortingEnum,
)
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetLinesOfActivityInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию и бизнес-единице',
        json_schema_extra={'example': 'Строй'},
        min_length=3,
    )
    sort_fields: list[LinesOfActivitySortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [LinesOfActivitySortingEnum.NAME, LinesOfActivitySortingEnum.BUSINESS_UNIT]},
    )

    def to_query(self) -> GetLinesOfActivityQuery:
        return GetLinesOfActivityQuery(
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
