from __future__ import annotations

from pydantic import Field

from src.api.web.tariffication.application.actions.get_additional_transport_expenses.result import (
    GetAdditionalTransportExpensesResult,
)
from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema


class AdditionalTransportExpenseListItemSchema(IDSchema, BaseSchema):
    name: str = Field(description='Наименование', json_schema_extra={'example': 'Доп. расход'})
    code: str = Field(description='Код', json_schema_extra={'example': '12345'})
    is_delivery_rate: bool | None = Field(description='Признак тарифа доставки', json_schema_extra={'example': True})


class GetAdditionalTransportExpensesResponse(OutputSchema):
    """Схема ответа списка дополнительных расходов на транспорт."""

    additional_transport_expenses: list[AdditionalTransportExpenseListItemSchema] = Field(
        description='Список дополнительных расходов на транспорт',
    )
    total_count: int = Field(description='Общее количество')

    @classmethod
    def from_result(cls, dto: GetAdditionalTransportExpensesResult) -> GetAdditionalTransportExpensesResponse:
        return cls(
            total_count=dto.total_count,
            additional_transport_expenses=[
                AdditionalTransportExpenseListItemSchema(
                    id=additional_transport_expense_dto.id,
                    name=additional_transport_expense_dto.name,
                    code=additional_transport_expense_dto.code,
                    is_delivery_rate=additional_transport_expense_dto.is_delivery_rate,
                )
                for additional_transport_expense_dto in dto.additional_transport_expenses
            ],
        )
