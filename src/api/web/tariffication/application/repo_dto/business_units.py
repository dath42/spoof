from __future__ import annotations

from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_business_units.sorting_enum import (
    BusinessUnitsSortingEnum,
)
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetBusinessUnitParentsRepoInput(RepoInput):
    max_nesting_depth: int


@dataclass(frozen=True)
class BusinessUnitParentRepoDTO:
    id: int
    name: str
    children: tuple[BusinessUnitParentRepoDTO, ...]
    is_allowed_for_query: bool


@dataclass(frozen=True)
class BusinessUnitParentsRepoOutput(RepoOutput):
    parents: tuple[BusinessUnitParentRepoDTO, ...]


@dataclass(frozen=True)
class GetBusinessUnitsRepoInput(RepoInput):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[BusinessUnitsSortingEnum, ...] | None = None


@dataclass(frozen=True)
class BusinessUnitForListRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class BusinessUnitsRepoOutput(RepoOutput):
    business_units: tuple[BusinessUnitForListRepoDTO, ...]
    total_count: int
