from __future__ import annotations

from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_regions.sorting_enum import RegionsSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetRegionParentsRepoInput(RepoInput):
    max_nesting_depth: int


@dataclass(frozen=True)
class RegionParentRepoDTO:
    id: int
    name: str
    regions: tuple[RegionParentRepoDTO, ...]
    is_allowed_for_query: bool


@dataclass(frozen=True)
class RegionParentsRepoOutput(RepoOutput):
    regions: tuple[RegionParentRepoDTO, ...]


@dataclass(frozen=True)
class GetRegionsRepoInput(RepoInput):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: list[RegionsSortingEnum] | None = None


@dataclass(frozen=True)
class RegionForListRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class RegionsRepoOutput(RepoOutput):
    regions: tuple[RegionForListRepoDTO, ...]
    total_count: int
