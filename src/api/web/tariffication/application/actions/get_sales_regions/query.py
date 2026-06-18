from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_sales_regions.sorting_enum import SalesRegionsSortingEnum
from src.api.web.tariffication.application.repo_dto.sales_regions import GetSalesRegionsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetSalesRegionsQuery(Query):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[SalesRegionsSortingEnum] | None = None

    def to_repo_dto(self) -> GetSalesRegionsRepoInput:
        return GetSalesRegionsRepoInput(
            parent_id=self.parent_id,
            search_str=self.search_str,
            pagination=self.pagination,
            sort_fields=self.sort_fields,
        )
