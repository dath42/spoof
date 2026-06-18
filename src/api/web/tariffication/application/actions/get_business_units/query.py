from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_business_units.sorting_enum import (
    BusinessUnitsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.business_units import (
    GetBusinessUnitsRepoInput,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetBusinessUnitsQuery(Query):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[BusinessUnitsSortingEnum, ...] | None = None

    def to_repo_dto(self) -> GetBusinessUnitsRepoInput:
        return GetBusinessUnitsRepoInput(
            parent_id=self.parent_id,
            search_str=self.search_str,
            pagination=self.pagination,
            sort_fields=self.sort_fields,
        )
