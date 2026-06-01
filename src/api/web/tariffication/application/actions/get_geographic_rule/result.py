from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from src.api.web.tariffication.application.repo_dto.geographic_rules import GeographicRuleRepoOutput
from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class GeographicRuleParentResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GeographicRuleDeliveryPlaceResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetGeographicRuleResult(Result):
    id: int
    name: str
    priority: int
    polygon: tuple[tuple[str, str]]
    is_archived: bool
    delivery_place: GeographicRuleDeliveryPlaceResultDTO
    parent: GeographicRuleParentResultDTO | None

    @classmethod
    def from_repo_dto(cls: type[Self], dto: GeographicRuleRepoOutput) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            priority=dto.priority,
            polygon=dto.polygon,
            is_archived=dto.is_archived,
            delivery_place=GeographicRuleDeliveryPlaceResultDTO(
                id=dto.delivery_place.id,
                name=dto.delivery_place.name,
            ),
            parent=GeographicRuleParentResultDTO(
                id=dto.parent.id,
                name=dto.parent.name,
            )
            if dto.parent
            else None,
        )
