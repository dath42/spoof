from pydantic import Field

from src.api.web.tariffication.application.actions.get_regions.query import GetRegionsQuery
from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetRegionsInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска',
        json_schema_extra={'example': 'Цемент'},
        min_length=3,
    )
    sort_fields: list[RegionsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [RegionsSortingEnum.NAME, RegionsSortingEnum.CODE]},
    )

    def to_query(self) -> GetRegionsQuery:
        return GetRegionsQuery(
            parent_id=self.parent_id,
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=self.sort_fields,
        )
