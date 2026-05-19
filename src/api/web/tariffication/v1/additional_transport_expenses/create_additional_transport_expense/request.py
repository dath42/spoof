from src.api.web.tariffication.v1.additional_transport_expenses.schemas import (
    AdditionalTransportExpensePayloadSchema,
)
from src.shared_kernel.adapters.schemas.base import InputSchema


class CreateAdditionalTransportExpenseRequest(AdditionalTransportExpensePayloadSchema, InputSchema):
    """Запрос создания дополнительных расходов на транспорт."""
