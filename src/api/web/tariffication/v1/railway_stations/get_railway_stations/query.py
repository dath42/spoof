from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.application.actions.get_railway_stations.query import GetRailwayStationsQuery
from src.api.web.tariffication.application.actions.get_railway_stations.sorting_enum import (
    GetRailwayStationsSortingEnum,
)
from src.shared_kernel.adapters.schemas.base import InputQuery
from src.shared_kernel.adapters.schemas.pagination import PaginationSchema
from src.shared_kernel.application.pagination import PageSizePagination


class GetRailwayStationsInputQuery(PaginationSchema, InputQuery):
    parent_id: int | None = Field(
        description='ID родительской папки',
        default=None,
        json_schema_extra={'example': 12},
        alias='parentID',
    )
    search_str: str | None = Field(
        description='Строка поиска',
        default=None,
        json_schema_extra={'example': 'Конкретная жд станция'},
    )
    sort_fields: list[GetRailwayStationsSortingEnum] | None = Field(
        default=None,
        description='Поля сортировки',
        json_schema_extra={'example': [GetRailwayStationsSortingEnum.NAME]},
    )

    def to_query(self) -> GetRailwayStationsQuery:
        return GetRailwayStationsQuery(
            parent_id=self.parent_id,
            search_str=self.search_str,
            sort_fields=tuple(self.sort_fields) if self.sort_fields else None,
            pagination=PageSizePagination(page=self.page, size=self.size),
        )
