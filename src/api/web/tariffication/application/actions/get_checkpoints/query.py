from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_checkpoints.sorting_enum import CheckpointsSortingEnum
from src.api.web.tariffication.application.repo_dto.checkpoints import GetCheckpointsRepoInput
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.application.query import Query


@dataclass(frozen=True)
class GetCheckpointsQuery(Query):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[CheckpointsSortingEnum] | None = None

    def to_repo_dto(self) -> GetCheckpointsRepoInput:
        return GetCheckpointsRepoInput(
            search_str=self.search_str,
            pagination=self.pagination,
            sort_fields=self.sort_fields,
        )
