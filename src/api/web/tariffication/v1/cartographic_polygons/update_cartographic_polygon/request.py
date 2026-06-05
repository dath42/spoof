from pydantic import Field

from src.api.web.tariffication.v1.cartographic_polygons.schemas import CartographicPolygonCreatePayloadSchema
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema


class UpdateCartographicPolygonRequest(IDSchema, CartographicPolygonCreatePayloadSchema, InputSchema):
    """Запрос обновления картографического полигона."""

    is_archived: bool = Field(description='Признак архивности')
