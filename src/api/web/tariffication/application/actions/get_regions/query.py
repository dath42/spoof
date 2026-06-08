from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.api.web.tariffication.application.repo_dto.regions import GetRegionsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetRegionsQuery(Query):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: list[RegionsSortingEnum] | None = None

    def to_repo_dto(self) -> GetRegionsRepoInput:
        return GetRegionsRepoInput(
            parent_id=self.parent_id,
            search_str=self.search_str,
            pagination=self.pagination,
            sort_fields=self.sort_fields,
        )
