from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense.query import (
    GetAdditionalTransportExpenseInputQuery,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense.response import (
    GetAdditionalTransportExpenseSchema,
)


get_additional_transport_expense_router_v1 = APIRouter()


@get_additional_transport_expense_router_v1.get(
    path='/{id}',
    name='Получение дополнительных расходов на транспорт',
    description='Возвращает детальную информацию по дополнительным расходам на транспорт',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetAdditionalTransportExpenseSchema,
)
async def get_additional_transport_expense_endpoint(
    input_query: GetAdditionalTransportExpenseInputQuery = Depends(),
):
    pass
