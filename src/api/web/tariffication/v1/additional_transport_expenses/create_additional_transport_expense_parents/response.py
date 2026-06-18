from typing import Self

from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema
from src.tariffication.application.additional_transport_expenses.actions.create_parent.result import (
    CreateAdditionalTransportExpenseParentResult,
)


class CreateAdditionalTransportExpenseParentResponse(IDSchema, OutputSchema):
    """Схема ответа на запрос создания папки для Доп расходов на транспорт"""

    @classmethod
    def from_result(cls: type[Self], dto: CreateAdditionalTransportExpenseParentResult) -> Self:
        return CreateAdditionalTransportExpenseParentResult(id=dto.id)
