from __future__ import annotations

from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_checkpoints.sorting_enum import CheckpointsSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetCheckpointsRepoInput(RepoInput):
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[CheckpointsSortingEnum] | None = None


@dataclass(frozen=True)
class CheckpointForListRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class CheckpointsRepoOutput(RepoOutput):
    checkpoints: tuple[CheckpointForListRepoDTO, ...]
    total_count: int
