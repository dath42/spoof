from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_cartographic_polygons.sorting_enum import (
    CartographicPolygonsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.cartographic_polygons import GetCartographicPolygonsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetCartographicPolygonsQuery(Query):
    parent_id: int | None
    search_str: str | None
    is_archived: bool | None
    region_id: int | None
    sort_fields: tuple[CartographicPolygonsSortingEnum] | None
    pagination: PageSizePagination

    def to_repo_dto(self) -> GetCartographicPolygonsRepoInput:
        return GetCartographicPolygonsRepoInput(
            parent_id=self.parent_id,
            search_str=self.search_str,
            is_archived=self.is_archived,
            region_id=self.region_id,
            sort_fields=self.sort_fields,
            pagination=self.pagination,
        )
