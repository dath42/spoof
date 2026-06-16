from typing import Self

from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema
from src.tariffication.application.product_groups.actions.create.result import CreateProductGroupResult


class CreateProductGroupResponse(IDSchema, OutputSchema):
    """Ответ на запрос создания группы товаров."""

    @classmethod
    def from_result(cls: type[Self], dto: CreateProductGroupResult) -> Self:
        return cls(id=dto.id)
