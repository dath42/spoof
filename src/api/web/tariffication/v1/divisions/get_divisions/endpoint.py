from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.divisions.get_divisions.query import GetDivisionsInputQuery
from src.api.web.tariffication.v1.divisions.get_divisions.response import GetDivisionsResponse
from src.users.application.repo.dto import GetSessionRepoOutput


get_divisions_router_v1 = APIRouter()


@get_divisions_router_v1.get(
    path='/',
    name='Получение списка подразделений',
    description='Возвращает список подразделений.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetDivisionsResponse,
)
async def get_divisions_endpoint(
    input_query: Annotated[GetDivisionsInputQuery, Query()],
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
