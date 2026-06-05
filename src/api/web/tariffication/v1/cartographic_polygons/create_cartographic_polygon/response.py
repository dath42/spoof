from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema


class CreateCartographicPolygonResponse(IDSchema, OutputSchema):
    """Ответ на запрос создания картографического полигона."""
