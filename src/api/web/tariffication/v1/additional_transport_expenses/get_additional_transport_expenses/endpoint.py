from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expenses.query import (
    GetAdditionalTransportExpensesInputQuery,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expenses.response import (
    GetAdditionalTransportExpensesResponse,
)


get_additional_transport_expenses_router_v1 = APIRouter()


@get_additional_transport_expenses_router_v1.get(
    path='/',
    name='Получение списка дополнительных расходов на транспорт',
    description='Возвращает список дополнительных расходов на транспорт.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetAdditionalTransportExpensesResponse,
)
async def get_additional_transport_expenses_endpoint(
    input_query: GetAdditionalTransportExpensesInputQuery = Depends(),
):
    pass
