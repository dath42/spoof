from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense_parents.query import (
    GetAdditionalTransportExpenseParentsInputQuery,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense_parents.response import (  # noqa: E501
    GetAdditionalTransportExpenseParentsResponse,
)


get_additional_transport_expense_parents_router_v1 = APIRouter()


@get_additional_transport_expense_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры дополнительных расходов на транспорт',
    description='Возвращает папочную структуру дополнительных расходов на транспорт.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetAdditionalTransportExpenseParentsResponse,
)
async def get_additional_transport_expense_parents_endpoint(
    input_query: GetAdditionalTransportExpenseParentsInputQuery = Depends(),
):
    pass
