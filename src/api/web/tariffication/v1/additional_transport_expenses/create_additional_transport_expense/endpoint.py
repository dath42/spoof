from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.additional_transport_expenses.create_additional_transport_expense.request import (
    CreateAdditionalTransportExpenseRequest,
)
from src.api.web.tariffication.v1.additional_transport_expenses.create_additional_transport_expense.response import (
    CreateAdditionalTransportExpenseResponse,
)


create_additional_transport_expense_router_v1 = APIRouter()


@create_additional_transport_expense_router_v1.post(
    path='/',
    name='Создать дополнительные расходы на транспорт',
    description='Возвращает ID сущности «Дополнительные расходы на транспорт»',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateAdditionalTransportExpenseResponse,
)
async def create_additional_transport_expense_endpoint(
    input_schema: CreateAdditionalTransportExpenseRequest,
):
    pass
