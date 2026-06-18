from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class CreateProductGroupRepoInput(RepoInput):
    name: str
    is_all_products_in_group_required: bool
    nomenclature_ids: tuple[int, ...]
    parent_id: int | None
    is_external: bool


@dataclass(frozen=True)
class UpdateProductGroupRepoInput(RepoInput):
    id: int
    name: str | None
    is_all_products_required: bool | None
    parent_id: int | None
    is_archived: bool | None
    nomenclature_ids: tuple[int, ...] | None


@dataclass(frozen=True)
class UpdateProductGroupRepoOutput(RepoOutput):
    id: int
    name: str | None
    is_all_products_required: bool | None
    parent_id: int | None
    is_external: bool | None
    is_archived: bool | None
    guid: UUID | None
    updated_at: datetime
    nomenclature_ids: list[int]


@dataclass(frozen=True)
class ProductGroupRepoOutput(RepoOutput):
    id: int
    name: str
    is_all_products_required: bool
    parent_id: int | None
    is_external: bool
    is_archived: bool
    guid: UUID
    created_at: datetime
    nomenclature_ids: tuple[int, ...]


@dataclass(frozen=True)
class ProductGroupParentRepoOutput(RepoOutput):
    id: int
    guid: UUID
    name: str
    parent_id: int | None
    created_at: datetime
    updated_at: datetime
    nested_depth: int


@dataclass(frozen=True)
class CreateProductGroupParentRepoInput(RepoInput):
    name: str
    parent_id: int | None
    nested_depth: int


@dataclass(frozen=True)
class UpdateProductGroupParentRepoInput(RepoInput):
    id: int
    name: str | None
    parent_id: int | None
    nested_depth: int
