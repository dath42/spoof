from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.additional_transport_expenses.update_additional_transport_expense.request import (
    UpdateAdditionalTransportExpenseRequest,
)


update_additional_transport_expense_router_v1 = APIRouter()


@update_additional_transport_expense_router_v1.put(
    path='/',
    name='Обновить дополнительные расходы на транспорт',
    description='Обновляет сущность «Дополнительные расходы на транспорт»',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_additional_transport_expense_endpoint(
    input_schema: UpdateAdditionalTransportExpenseRequest,
):
    pass
