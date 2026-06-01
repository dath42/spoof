from pydantic import Field

from src.api.web.tariffication.application.actions.get_product_group.query import GetProductGroupQuery
from src.shared_kernel.adapters.schemas.base import InputQuery


class GetProductGroupInputQuery(InputQuery):
    """Параметры получения группы товаров по идентификатору."""

    id: int = Field(description='ID сущности', json_schema_extra={'example': 123}, gt=0)

    def to_query(self) -> GetProductGroupQuery:
        return GetProductGroupQuery(id=self.id)
