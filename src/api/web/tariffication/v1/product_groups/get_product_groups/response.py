from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


class ProductGroupListItemSchema(BaseSchema):
    """Элемент списка групп товаров."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название', json_schema_extra={'example': 'Вата'})
    is_archived: bool = Field(description='Признак архивности')


class GetProductGroupsResponse(OutputSchema):
    """Схема ответа получения списка групп товаров."""

    product_groups: list[ProductGroupListItemSchema] = Field(description='Группы товаров')
    total_count: int = Field(description='Общее количество')
