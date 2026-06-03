from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.geographic_rules import (
        GeographicRuleParentDTO,
        GeographicRuleParentsRepoOutput,
    )


@dataclass(frozen=True)
class GeographicRuleParentResultDTO:
    id: int
    name: str
    children: tuple[GeographicRuleParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: GeographicRuleParentDTO) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            children=tuple(cls.from_repo_dto(child) for child in dto.children),
        )


@dataclass(frozen=True)
class GetGeographicRuleParentsResult(Result):
    parents: tuple[GeographicRuleParentResultDTO, ...]

    @classmethod
    def from_repo_dto(cls: type[Self], dto: GeographicRuleParentsRepoOutput) -> Self:
        return cls(parents=tuple(GeographicRuleParentResultDTO.from_repo_dto(parent) for parent in dto.parents))
