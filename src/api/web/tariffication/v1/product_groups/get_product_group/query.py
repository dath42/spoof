from pydantic import Field

from src.shared_kernel.adapters.schemas.base import InputQuery


class GetProductGroupInputQuery(InputQuery):
    """Параметры получения группы товаров по идентификатору."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)
