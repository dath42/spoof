from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.business_units import (
        BusinessUnitParentRepoDTO,
        BusinessUnitParentsRepoOutput,
    )


@dataclass(frozen=True)
class BusinessUnitParentResultDTO:
    id: int
    name: str
    children: tuple[BusinessUnitParentResultDTO, ...]
    is_allowed_for_query: bool

    @classmethod
    def from_repo_dto(cls: type[Self], dto: BusinessUnitParentRepoDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            children=tuple(cls.from_repo_dto(child) for child in dto.children),
            is_allowed_for_query=dto.is_allowed_for_query,
        )


@dataclass(frozen=True)
class GetBusinessUnitParentsResult(Result):
    parents: tuple[BusinessUnitParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: BusinessUnitParentsRepoOutput) -> Self:
        return cls(
            parents=tuple(BusinessUnitParentResultDTO.from_repo_dto(parent) for parent in dto.parents),
        )
