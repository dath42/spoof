from __future__ import annotations

from typing import TYPE_CHECKING, Self

from pydantic import Field

from src.api.web.tariffication.v1.cartographic_polygons.schemas import (
    CartographicPolygonListItemSchema,
    DeliveryPlaceSchema,
)
from src.shared_kernel.adapters.schemas.base import OutputSchema


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygons.result import (
        GetCartographicPolygonsResult,
    )


class GetCartographicPolygonsResponse(OutputSchema):
    """Схема ответа получения списка картографических полигонов."""

    cartographic_polygons: list[CartographicPolygonListItemSchema] = Field(description='Картографические полигоны')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetCartographicPolygonsResult) -> Self:
        return cls(
            cartographic_polygons=[
                CartographicPolygonListItemSchema(
                    id=cartographic_polygon.id,
                    name=cartographic_polygon.name,
                    priority=cartographic_polygon.priority,
                    is_archived=cartographic_polygon.is_archived,
                    delivery_place=DeliveryPlaceSchema(
                        id=cartographic_polygon.delivery_place.id,
                        name=cartographic_polygon.delivery_place.name,
                    ),
                )
                for cartographic_polygon in dto.cartographic_polygons
            ],
            total_count=dto.total_count,
        )
