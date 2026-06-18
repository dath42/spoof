from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.lines_of_activity.get_lines_of_activity.query import GetLinesOfActivityInputQuery
from src.api.web.tariffication.v1.lines_of_activity.get_lines_of_activity.response import GetLinesOfActivityResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_lines_of_activity_router_v1 = APIRouter()


@get_lines_of_activity_router_v1.get(
    path='/',
    name='Получение списка направлений деятельности',
    description='Возвращает список направлений деятельности.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetLinesOfActivityResponse,
)
async def get_lines_of_activity_endpoint(
    input_query: Annotated[GetLinesOfActivityInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
