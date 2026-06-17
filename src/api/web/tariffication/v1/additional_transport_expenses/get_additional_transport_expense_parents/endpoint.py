from typing import Annotated

from fastapi import APIRouter, Query, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense_parents.query import (
    GetAdditionalTransportExpenseParentsInputQuery,
)
from src.api.web.tariffication.v1.additional_transport_expenses.get_additional_transport_expense_parents.response import (  # noqa: E501
    GetAdditionalTransportExpenseParentsResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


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
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
    input_query: Annotated[GetAdditionalTransportExpenseParentsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
):
    query = input_query.to_query()
    result = await app_pool[APIApplication].call_query_action(query=query)
    return GetAdditionalTransportExpenseParentsResponse.from_result(result)
