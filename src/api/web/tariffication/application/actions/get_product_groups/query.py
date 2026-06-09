from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.api.web.tariffication.application.repo_dto.product_groups import GetProductGroupsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetProductGroupsQuery(Query):
    parent_id: int | None
    search_str: str | None
    is_archived: bool | None
    sort_fields: tuple[ProductGroupsSortingEnum] | None
    pagination: PageSizePagination

    def to_repo_dto(self) -> GetProductGroupsRepoInput:
        return GetProductGroupsRepoInput(
            parent_id=self.parent_id,
            search_str=self.search_str,
            is_archived=self.is_archived,
            sort_fields=self.sort_fields,
            pagination=self.pagination,
        )
