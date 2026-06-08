from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from src.api.web.tariffication.application.repo_dto.cartographic_polygons import CartographicPolygonRepoOutput
from src.shared_kernel.application.result import Result


@dataclass(frozen=True)
class CartographicPolygonParentResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class CartographicPolygonDeliveryPlaceResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class GetCartographicPolygonResult(Result):
    id: int
    name: str
    priority: int
    polygon: tuple[tuple[str, str]]
    is_archived: bool
    delivery_place: CartographicPolygonDeliveryPlaceResultDTO
    parent: CartographicPolygonParentResultDTO | None

    @classmethod
    def from_repo_dto(cls: type[Self], dto: CartographicPolygonRepoOutput) -> Self:
        return cls(
            id=dto.id,
            name=dto.name,
            priority=dto.priority,
            polygon=dto.polygon,
            is_archived=dto.is_archived,
            delivery_place=CartographicPolygonDeliveryPlaceResultDTO(
                id=dto.delivery_place.id,
                name=dto.delivery_place.name,
            ),
            parent=CartographicPolygonParentResultDTO(
                id=dto.parent.id,
                name=dto.parent.name,
            )
            if dto.parent
            else None,
        )
