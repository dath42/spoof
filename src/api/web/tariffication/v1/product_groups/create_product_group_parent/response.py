from typing import Self

from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema
from src.tariffication.application.product_groups.actions.create_parent.result import CreateProductGroupParentResult


class CreateProductGroupParentResponse(IDSchema, OutputSchema):
    @classmethod
    def from_result(cls: type[Self], dto: CreateProductGroupParentResult) -> Self:
        return cls(id=dto.id)
