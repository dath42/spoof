from pydantic import Field, field_validator

from src.api.web.tariffication.application.actions.get_sales_regions.query import GetSalesRegionsQuery
from src.api.web.tariffication.application.actions.get_sales_regions.sorting_enum import SalesRegionsSortingEnum
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetSalesRegionsInputQuery(InputQuery, PaginationSchema, ParentIDSchema):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию и стране',
        json_schema_extra={'example': 'Моск'},
    )
    sort_fields: list[SalesRegionsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [SalesRegionsSortingEnum.NAME, SalesRegionsSortingEnum.COUNTRY_NAME]},
    )

    @field_validator('search_str', mode='before')
    @classmethod
    def normalize_search_str(cls, value: str | None) -> str | None:
        if value is not None and len(value) < 3:
            return None
        return value

    def to_query(self) -> GetSalesRegionsQuery:
        return GetSalesRegionsQuery(
            parent_id=self.parent_id,
            search_str=self.search_str,
            pagination=PageSizePagination(page=self.page, size=self.size),
            sort_fields=self.sort_fields,
        )
