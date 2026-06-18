from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.strategic_business_units import (
        StrategicBusinessUnitParentRepoDTO,
        StrategicBusinessUnitParentsRepoOutput,
    )


@dataclass(frozen=True)
class StrategicBusinessUnitParentResultDTO:
    id: int
    name: str
    children: tuple[StrategicBusinessUnitParentResultDTO, ...]
    is_allowed_for_query: bool

    @classmethod
    def from_repo_dto(cls: type[Self], dto: StrategicBusinessUnitParentRepoDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            children=tuple(cls.from_repo_dto(child) for child in dto.children),
            is_allowed_for_query=dto.is_allowed_for_query,
        )


@dataclass(frozen=True)
class GetStrategicBusinessUnitParentsResult(Result):
    parents: tuple[StrategicBusinessUnitParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: StrategicBusinessUnitParentsRepoOutput) -> Self:
        return cls(
            parents=tuple(StrategicBusinessUnitParentResultDTO.from_repo_dto(parent) for parent in dto.parents),
        )
