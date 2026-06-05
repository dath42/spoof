from __future__ import annotations

from dataclasses import dataclass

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
