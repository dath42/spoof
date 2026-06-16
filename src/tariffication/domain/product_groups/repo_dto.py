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
