from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from src.shared_kernel.application.result import Result


if TYPE_CHECKING:
    from src.api.web.tariffication.application.repo_dto.cartographic_polygons import CartographicPolygonsRepoOutput


@dataclass(frozen=True)
class CartographicPolygonDeliveryPlaceResultDTO:
    id: int
    name: str


@dataclass(frozen=True)
class CartographicPolygonForListResultDTO:
    id: int
    name: str
    priority: int
    is_archived: bool
    delivery_place: CartographicPolygonDeliveryPlaceResultDTO


@dataclass(frozen=True)
class GetCartographicPolygonsResult(Result):
    cartographic_polygons: tuple[CartographicPolygonForListResultDTO, ...]
    total_count: int

    @classmethod
    def from_repo_dto(cls: type[Self], dto: CartographicPolygonsRepoOutput) -> Self:
        return cls(
            cartographic_polygons=tuple(
                CartographicPolygonForListResultDTO(
                    id=cartographic_polygon.id,
                    name=cartographic_polygon.name,
                    priority=cartographic_polygon.priority,
                    is_archived=cartographic_polygon.is_archived,
                    delivery_place=CartographicPolygonDeliveryPlaceResultDTO(
                        id=cartographic_polygon.delivery_place.id,
                        name=cartographic_polygon.delivery_place.name,
                    ),
                )
                for cartographic_polygon in dto.cartographic_polygons
            ),
            total_count=dto.total_count,
        )
