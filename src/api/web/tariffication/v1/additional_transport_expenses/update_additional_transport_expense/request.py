from pydantic import Field

from src.api.web.tariffication.v1.additional_transport_expenses.schemas import (
    AdditionalTransportExpensePayloadSchema,
)
from src.shared_kernel.adapters.schemas.base import IDSchema, InputSchema


class UpdateAdditionalTransportExpenseRequest(IDSchema, AdditionalTransportExpensePayloadSchema, InputSchema):
    """Запрос обновления дополнительных расходов на транспорт."""

    is_archived: bool = Field(description='Признак архивности')
