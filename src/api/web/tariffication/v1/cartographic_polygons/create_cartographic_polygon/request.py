from src.api.web.tariffication.v1.cartographic_polygons.schemas import CartographicPolygonCreatePayloadSchema
from src.shared_kernel.adapters.schemas.base import InputSchema


class CreateCartographicPolygonRequest(CartographicPolygonCreatePayloadSchema, InputSchema):
    """Запрос создания картографического полигона."""
