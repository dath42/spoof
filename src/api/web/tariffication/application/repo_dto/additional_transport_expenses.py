from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.api.web.tariffication.application.actions.get_additional_transport_expenses.query import (
    AdditionalTransportExpensesSortingEnum,
)
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


if TYPE_CHECKING:
    from src.shared_kernel.application.pagination import PageSizePagination


@dataclass(frozen=True)
class AdditionalTransportExpensesParentRepoDTO:
    id: int
    name: str
    children: list[AdditionalTransportExpensesParentRepoDTO]


@dataclass(frozen=True)
class GetAdditionalTransportExpensesParentsRepoOutput(RepoOutput):
    parents: tuple[AdditionalTransportExpensesParentRepoDTO, ...]


@dataclass(frozen=True)
class GetAdditionalTransportExpensesRepoInput(RepoInput):
    search_str: str | None
    parent_id: int | None
    is_archived: bool | None
    pagination: PageSizePagination
    sort_fields: list[AdditionalTransportExpensesSortingEnum] | None


@dataclass(frozen=True)
class AdditionalTransportExpenseRepoDTO:
    id: int
    name: str
    code: str
    is_delivery_rate: bool | None


@dataclass(frozen=True)
class GetAdditionalTransportExpensesRepoOutput(RepoOutput):
    additional_transport_expenses: tuple[AdditionalTransportExpenseRepoDTO, ...]
    total_count: int
