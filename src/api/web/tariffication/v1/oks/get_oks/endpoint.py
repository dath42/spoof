from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.oks.get_oks.query import GetOksInputQuery
from src.api.web.tariffication.v1.oks.get_oks.response import GetOksResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_oks_router_v1 = APIRouter()


@get_oks_router_v1.get(
    path='/',
    name='Получение списка ОКС подразделений',
    description='Возвращает список ОКС подразделений.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetOksResponse,
)
async def get_oks_endpoint(
    input_query: Annotated[GetOksInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
