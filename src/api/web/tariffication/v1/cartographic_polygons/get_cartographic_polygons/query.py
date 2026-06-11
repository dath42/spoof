from pydantic import Field

from src.api.web.tariffication.application.actions.get_cartographic_polygons.query import GetCartographicPolygonsQuery
from src.api.web.tariffication.application.actions.get_cartographic_polygons.sorting_enum import (
    CartographicPolygonsSortingEnum,
)
from src.api.web.tariffication.common_schemas import ParentIDSchema
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetCartographicPolygonsInputQuery(PaginationSchema, ParentIDSchema, InputQuery):
    search_str: str | None = Field(
        default=None,
        description='Строка поиска',
        json_schema_extra={'example': 'Зона'},
        min_length=3,
    )
    is_archived: bool | None = Field(
        default=None,
        description='Признак архивности',
        json_schema_extra={'example': False},
    )
    region_id: int | None = Field(default=None, description='Регион доставки', json_schema_extra={'example': 123})
    sort_fields: list[CartographicPolygonsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [CartographicPolygonsSortingEnum.NAME, CartographicPolygonsSortingEnum.CODE]},
    )

    def to_query(self) -> GetCartographicPolygonsQuery:
        return GetCartographicPolygonsQuery(
            parent_id=self.parent_id,
            search_str=self.search_str,
            is_archived=self.is_archived,
            region_id=self.region_id,
            sort_fields=tuple(self.sort_fields) if self.sort_fields is not None else None,
            pagination=PageSizePagination(page=self.page, size=self.size),
        )
