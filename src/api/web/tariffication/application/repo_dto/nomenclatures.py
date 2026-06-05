from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_nomenclatures.query import NomenclatureSortingEnum
    from src.shared_kernel.application.pagination import PageSizePagination


@dataclass(frozen=True)
class NomenclaturesParentRepoDTO:
    id: int
    name: str
    children: list[NomenclaturesParentRepoDTO]


@dataclass(frozen=True)
class GetNomenclatureParentsRepoOutput(RepoOutput):
    parents: list[NomenclaturesParentRepoDTO]


@dataclass(frozen=True)
class GetNomenclaturesRepoInput(RepoInput):
    search_str: str | None
    parent_id: int | None
    pagination: PageSizePagination
    sort_fields: list[NomenclatureSortingEnum] | None


@dataclass(frozen=True)
class NomenclatureRepoDTO:
    id: int
    name: str
    code: str


@dataclass(frozen=True)
class GetNomenclaturesRepoOutput(RepoOutput):
    nomenclatures: list[NomenclatureRepoDTO]
    total_count: int
