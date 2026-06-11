from __future__ import annotations

from src.shared_kernel.adapters.schemas.base import IDSchema, OutputSchema
from src.tariffication.application.additional_transport_expenses.actions.create.result import (
    CreateAdditionalTransportExpenseResult,
)


class CreateAdditionalTransportExpenseResponse(IDSchema, OutputSchema):
    """Ответ на запрос создания дополнительных расходов на транспорт."""

    @classmethod
    def from_result(cls, dto: CreateAdditionalTransportExpenseResult) -> CreateAdditionalTransportExpenseResponse:
        return cls(id=dto.id)
