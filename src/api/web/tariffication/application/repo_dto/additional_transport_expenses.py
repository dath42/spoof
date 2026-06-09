from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.domain.dto.repo_dto import RepoOutput


@dataclass(frozen=True)
class AdditionalTransportExpensesParentRepoDTO:
    id: int
    name: str
    children: list[AdditionalTransportExpensesParentRepoDTO]


@dataclass(frozen=True)
class GetAdditionalTransportExpensesParentsRepoOutput(RepoOutput):
    parents: tuple[AdditionalTransportExpensesParentRepoDTO, ...]
