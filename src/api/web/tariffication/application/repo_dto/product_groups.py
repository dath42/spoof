from __future__ import annotations

from dataclasses import dataclass

from src.api.web.tariffication.application.actions.get_product_groups.sorting_enum import ProductGroupsSortingEnum
from src.shared_kernel.application.pagination import PageSizePagination
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetProductGroupRepoInput(RepoInput):
    id: int


@dataclass(frozen=True)
class GetProductGroupsRepoInput(RepoInput):
    parent_id: int | None
    search_str: str | None
    is_archived: bool | None
    pagination: PageSizePagination
    sort_fields: tuple[ProductGroupsSortingEnum] | None = None


@dataclass(frozen=True)
class GetProductGroupParentsRepoInput(RepoInput):
    max_nesting_depth: int


@dataclass(frozen=True)
class ProductGroupParentRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class ProductGroupNomenclatureRepoDTO:
    id: int
    name: str


@dataclass(frozen=True)
class ProductGroupRepoOutput(RepoOutput):
    id: int
    name: str
    code: str
    is_all_products_in_group_required: bool
    parent: ProductGroupParentRepoDTO | None
    nomenclatures: tuple[ProductGroupNomenclatureRepoDTO, ...]
    is_archived: bool


@dataclass(frozen=True)
class ProductGroupForListRepoDTO:
    id: int
    name: str
    is_archived: bool


@dataclass(frozen=True)
class ProductGroupsRepoOutput(RepoOutput):
    product_groups: tuple[ProductGroupForListRepoDTO, ...]
    total_count: int


@dataclass(frozen=True)
class ProductGroupParentDTO:
    id: int
    name: str
    children: tuple[ProductGroupParentDTO, ...]


@dataclass(frozen=True)
class ProductGroupParentsRepoOutput(RepoOutput):
    parents: tuple[ProductGroupParentDTO, ...]
