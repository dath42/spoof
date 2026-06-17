from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_regions.result import GetRegionsResult
from src.api.web.tariffication.v1.regions.get_regions.query import GetRegionsInputQuery
from src.api.web.tariffication.v1.regions.get_regions.response import GetRegionsResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_regions.query import GetRegionsQuery


get_regions_router_v1 = APIRouter()


@get_regions_router_v1.get(
    path='/',
    name='Получение списка регионов',
    description='Возвращает список регионов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetRegionsResponse,
)
async def get_regions_endpoint(
    input_query: Annotated[GetRegionsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query: GetRegionsQuery = input_query.to_query()
    result: GetRegionsResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetRegionsResponse.from_result(dto=result)
