from typing import Annotated

from fastapi import APIRouter, Query, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.vehicle_types.get_vehicle_types.query import GetVehicleTypesInputQuery
from src.api.web.tariffication.v1.vehicle_types.get_vehicle_types.response import GetVehicleTypesResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_vehicle_types_router_v1 = APIRouter()


@get_vehicle_types_router_v1.get(
    path='/',
    name='Получение списка "Вид транспортных средств".',
    description='Возвращает список "Вид транспортных средств".',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetVehicleTypesResponse,
)
async def get_vehicle_types_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    input_query: Annotated[GetVehicleTypesInputQuery, Query()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
) -> GetVehicleTypesResponse:
    result = await app_pool[APIApplication].call_query_action(query=input_query.to_query())
    return GetVehicleTypesResponse.from_result(dto=result)
