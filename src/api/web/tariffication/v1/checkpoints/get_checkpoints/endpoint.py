from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_checkpoints.result import GetCheckpointsResult
from src.api.web.tariffication.v1.checkpoints.get_checkpoints.query import GetCheckpointsInputQuery
from src.api.web.tariffication.v1.checkpoints.get_checkpoints.response import GetCheckpointsResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_checkpoints.query import GetCheckpointsQuery


get_checkpoints_router_v1 = APIRouter()


@get_checkpoints_router_v1.get(
    path='/',
    name='Получение списка КПП',
    description='Возвращает список контрольно-пропускных пунктов с поиском по наименованию.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetCheckpointsResponse,
)
async def get_checkpoints_endpoint(
    input_query: Annotated[GetCheckpointsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query: GetCheckpointsQuery = input_query.to_query()
    result: GetCheckpointsResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetCheckpointsResponse.from_result(dto=result)
