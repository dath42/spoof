from typing import Annotated, cast

from fastapi import APIRouter, Depends, Query, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_railway_stations.result import GetRailwayStationsResult
from src.api.web.tariffication.v1.railway_stations.get_railway_stations.query import GetRailwayStationsInputQuery
from src.api.web.tariffication.v1.railway_stations.get_railway_stations.response import GetRailwayStationsResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_railway_stations_router_v1 = APIRouter()


@get_railway_stations_router_v1.get(
    path='/',
    name='Получение списка ЖД станций',
    description='Возвращает список ЖД станций.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetRailwayStationsResponse,
)
async def get_railway_stations_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    input_query: Annotated[GetRailwayStationsInputQuery, Query()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    result = await app_pool[APIApplication].call_query_action(query=input_query.to_query())
    return GetRailwayStationsResponse.from_result(dto=cast(GetRailwayStationsResult, result))
