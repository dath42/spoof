from pydantic import Field

from src.api.web.tariffication.application.actions.get_product_groups.query import GetProductGroupsQuery
from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetProductGroupsInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска по наименованию группы товаров',
        json_schema_extra={'example': 'Вата'},
        min_length=3,
    )
    is_archived: bool | None = Field(
        default=None,
        description='Признак архивности',
        json_schema_extra={'example': True},
    )
    sort_fields: list[ProductGroupsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [ProductGroupsSortingEnum.NAME, ProductGroupsSortingEnum.CODE]},
    )

    def to_query(self) -> GetProductGroupsQuery:
        return GetProductGroupsQuery(
            parent_id=self.parent_id,
            search_str=self.search_str,
            is_archived=self.is_archived,
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
            pagination=PageSizePagination(page=self.page, size=self.size),
        )
