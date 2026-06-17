from typing import Annotated, cast

from fastapi import APIRouter, Depends, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_railway_station_parents.query import (
    GetRailwayStationParentsQuery,
)
from src.api.web.tariffication.application.actions.get_railway_station_parents.result import (
    GetRailwayStationParentsResult,
)
from src.api.web.tariffication.v1.railway_stations.get_railway_station_parents.response import (
    GetRailwayStationParentsResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_railway_station_parents_router_v1 = APIRouter()


@get_railway_station_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры ЖД станций',
    description='Возвращает папочную структуру ЖД станций.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetRailwayStationParentsResponse,
)
async def get_railway_station_parents_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    result = await app_pool[APIApplication].call_query_action(query=GetRailwayStationParentsQuery())
    return GetRailwayStationParentsResponse.from_result(dto=cast(GetRailwayStationParentsResult, result))
