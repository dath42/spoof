from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.sales_regions import (
        GetSalesRegionParentsRepoOutput,
        SalesRegionParentRepoDTO,
    )


@dataclass(frozen=True)
class SalesRegionParentResultDTO:
    id: int
    name: str
    children: tuple[SalesRegionParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: SalesRegionParentRepoDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            children=tuple(cls.from_repo_dto(child) for child in dto.children),
        )


@dataclass(frozen=True)
class GetSalesRegionParentsResult(Result):
    parents: tuple[SalesRegionParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: GetSalesRegionParentsRepoOutput) -> Self:
        return cls(parents=tuple(SalesRegionParentResultDTO.from_repo_dto(parent) for parent in dto.parents))
