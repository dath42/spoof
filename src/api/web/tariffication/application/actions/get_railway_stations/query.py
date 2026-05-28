from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_railway_stations.sorting_enum import (
    GetRailwayStationsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.railway_stations import GetRailwayStationsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetRailwayStationsQuery(Query):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[GetRailwayStationsSortingEnum, ...] | None

    def to_repo_input(self) -> GetRailwayStationsRepoInput:
        return GetRailwayStationsRepoInput(
            parent_id=self.parent_id,
            search_str=self.search_str,
            pagination=self.pagination,
            sort_fields=self.sort_fields,
        )
