from pydantic import Field

from src.shared_kernel.adapters.schemas.base import BaseSchema, IDSchema, OutputSchema


class AdditionalTransportExpenseListItemSchema(IDSchema, BaseSchema):
    name: str = Field(description='Наименование', json_schema_extra={'example': 'Доп. расход'})
    is_delivery_rate: bool = Field(description='Признак тарифа доставки', json_schema_extra={'example': True})


class GetAdditionalTransportExpensesResponse(OutputSchema):
    """Схема ответа списка дополнительных расходов на транспорт."""

    additional_transport_expenses: list[AdditionalTransportExpenseListItemSchema] = Field(
        description='Список дополнительных расходов на транспорт',
    )
    total_count: int = Field(description='Общее количество')
