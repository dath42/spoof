from typing import Self

from pydantic import Field

from src.api.web.tariffication.application.actions.get_product_groups.result import GetProductGroupsResult
from src.shared_kernel.adapters.schemas.base import BaseSchema, OutputSchema


class ProductGroupListItemSchema(BaseSchema):
    """Элемент списка групп товаров."""

    id: int = Field(alias='ID', description='ID сущности', json_schema_extra={'example': 12333})
    name: str = Field(description='Название', json_schema_extra={'example': 'Вата'})
    is_archived: bool = Field(description='Признак архивности', json_schema_extra={'example': False})


class GetProductGroupsResponse(OutputSchema):
    """Схема ответа получения списка групп товаров."""

    product_groups: list[ProductGroupListItemSchema] = Field(description='Группы товаров')
    total_count: int = Field(description='Общее количество', json_schema_extra={'example': 100})

    @classmethod
    def from_result(cls: type[Self], dto: GetProductGroupsResult) -> Self:
        return cls(
            product_groups=[
                ProductGroupListItemSchema(
                    id=product_group.id,
                    name=product_group.name,
                    is_archived=product_group.is_archived,
                )
                for product_group in dto.product_groups
            ],
            total_count=dto.total_count,
        )
