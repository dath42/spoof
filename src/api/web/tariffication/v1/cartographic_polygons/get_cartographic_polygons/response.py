from pydantic import Field

from src.api.web.tariffication.v1.cartographic_polygons.schemas import CartographicPolygonListItemSchema
from src.shared_kernel.adapters.schemas.base import OutputSchema


class GetCartographicPolygonsResponse(OutputSchema):
    """Схема ответа получения списка картографических полигонов."""

    cartographic_polygons: list[CartographicPolygonListItemSchema] = Field(description='Картографические полигоны')
    total_count: int = Field(description='Общее количество')
