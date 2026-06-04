from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class GetProductGroupRepoInput(RepoInput):
    id: int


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
    nomenclatures: tuple[ProductGroupNomenclatureRepoDTO]
    is_archived: bool
