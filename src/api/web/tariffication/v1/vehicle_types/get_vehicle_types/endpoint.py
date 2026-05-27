from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.vehicle_types.get_vehicle_types.query import GetVehicleTypesInputQuery
from src.api.web.tariffication.v1.vehicle_types.get_vehicle_types.response import GetVehicleTypesResponse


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
    input_query: GetVehicleTypesInputQuery = Depends(),
):
    pass
