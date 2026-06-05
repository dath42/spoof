from pydantic import Field

from src.api.web.tariffication.application.actions.get_cartographic_polygon.query import GetCartographicPolygonQuery
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetCartographicPolygonInputQuery(InputQuery):
    """Параметры получения картографического полигона по идентификатору."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)

    def to_query(self) -> GetCartographicPolygonQuery:
        return GetCartographicPolygonQuery(id=self.id)
