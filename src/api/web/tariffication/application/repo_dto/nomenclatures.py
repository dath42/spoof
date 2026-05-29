from __future__ import annotations

from dataclasses import dataclass

from src.shared_kernel.domain.dto.repo_dto import RepoOutput


@dataclass(frozen=True)
class NomenclaturesParentRepoDTO:
    id: int
    name: str
    children: list[NomenclaturesParentRepoDTO]


@dataclass(frozen=True)
class GetNomenclatureParentsRepoOutput(RepoOutput):
    parents: list[NomenclaturesParentRepoDTO]
