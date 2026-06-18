from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_strategic_business_units.sorting_enum import (
    StrategicBusinessUnitsSortingEnum,
)
from src.api.web.tariffication.application.repo_dto.strategic_business_units import (
    GetStrategicBusinessUnitsRepoInput,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetStrategicBusinessUnitsQuery(Query):
    parent_id: int | None
    search_str: str | None
    code: str | None
    pagination: PageSizePagination
    sort_fields: tuple[StrategicBusinessUnitsSortingEnum, ...] | None = None

    def to_repo_dto(self) -> GetStrategicBusinessUnitsRepoInput:
        return GetStrategicBusinessUnitsRepoInput(
            parent_id=self.parent_id,
            search_str=self.search_str,
            code=self.code,
            pagination=self.pagination,
            sort_fields=self.sort_fields,
        )
