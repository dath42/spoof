from pydantic import Field

from src.api.web.tariffication.application.actions.get_uom_classifiers.query import GetUomClassifiersQuery
from src.api.web.tariffication.application.actions.get_uom_classifiers.sorting_enum import UomClassifiersSortingEnum
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetUomClassifiersInputQuery(InputQuery, PaginationSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию и сокращённому названию',
        json_schema_extra={'example': 'метр'},
        min_length=3,
    )
    sort_fields: list[UomClassifiersSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [UomClassifiersSortingEnum.NAME, UomClassifiersSortingEnum.SHORT_NAME]},
    )

    def to_query(self) -> GetUomClassifiersQuery:
        return GetUomClassifiersQuery(
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
        )
