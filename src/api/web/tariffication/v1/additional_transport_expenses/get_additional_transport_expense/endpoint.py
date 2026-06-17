from typing import Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_additional_transport_expense.result import (
    GetAdditionalTransportExpenseResult,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense.query import (
    GetAdditionalTransportExpenseInputQuery,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense.response import (
    GetAdditionalTransportExpenseSchema,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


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
    input_query: Annotated[GetAdditionalTransportExpenseInputQuery, Depends()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query = input_query.to_query()
    result: GetAdditionalTransportExpenseResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetAdditionalTransportExpenseSchema.from_result(dto=result)
