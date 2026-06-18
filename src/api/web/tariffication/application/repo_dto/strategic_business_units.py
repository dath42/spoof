from __future__ import annotations

from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_strategic_business_units.sorting_enum import (
    StrategicBusinessUnitsSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetStrategicBusinessUnitParentsRepoInput(RepoInput):
    max_nesting_depth: int


@dataclass(frozen=True)
class StrategicBusinessUnitParentRepoDTO:
    id: int
    name: str
    children: tuple[StrategicBusinessUnitParentRepoDTO, ...]
    is_allowed_for_query: bool


@dataclass(frozen=True)
class StrategicBusinessUnitParentsRepoOutput(RepoOutput):
    parents: tuple[StrategicBusinessUnitParentRepoDTO, ...]


@dataclass(frozen=True)
class GetStrategicBusinessUnitsRepoInput(RepoInput):
    parent_id: int | None
    search_str: str | None
    code: str | None
    pagination: PageSizePagination
    sort_fields: tuple[StrategicBusinessUnitsSortingEnum, ...] | None = None


@dataclass(frozen=True)
class StrategicBusinessUnitForListRepoDTO:
    id: int
    name: str
    code: str


@dataclass(frozen=True)
class StrategicBusinessUnitsRepoOutput(RepoOutput):
    strategic_business_units: tuple[StrategicBusinessUnitForListRepoDTO, ...]
    total_count: int
