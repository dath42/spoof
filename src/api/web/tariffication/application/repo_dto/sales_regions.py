from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_sales_regions.sorting_enum import SalesRegionsSortingEnum


@dataclass(frozen=True)
class SalesRegionParentRepoDTO:
    id: int
    name: str
    children: tuple[SalesRegionParentRepoDTO, ...]


@dataclass(frozen=True)
class GetSalesRegionParentsRepoOutput(RepoOutput):
    parents: tuple[SalesRegionParentRepoDTO, ...]


@dataclass(frozen=True)
class GetSalesRegionsRepoInput(RepoInput):
    parent_id: int | None
    search_str: str | None
    pagination: PageSizePagination
    sort_fields: tuple[SalesRegionsSortingEnum, ...] | None = None


@dataclass(frozen=True)
class SalesRegionRepoDTO:
    id: int
    name: str
    sales_region_parent: int


@dataclass(frozen=True)
class GetSalesRegionsRepoOutput(RepoOutput):
    sales_regions: tuple[SalesRegionRepoDTO, ...]
    total_count: int
