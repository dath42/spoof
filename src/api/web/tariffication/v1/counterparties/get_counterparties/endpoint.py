from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.counterparties.get_counterparties.query import GetCounterpartiesInputQuery
from src.api.web.tariffication.v1.counterparties.get_counterparties.response import GetCounterpartiesResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_counterparties_router_v1 = APIRouter()


@get_counterparties_router_v1.get(
    path='/',
    name='Получение списка контрагентов',
    description='Возвращает список контрагентов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetCounterpartiesResponse,
)
async def get_counterparties_endpoint(
    input_query: Annotated[GetCounterpartiesInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
