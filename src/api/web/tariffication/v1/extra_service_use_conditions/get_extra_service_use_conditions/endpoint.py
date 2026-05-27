from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_conditions.query import (
    GetExtraServicesUseConditionsInputQuery,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_conditions.response import (
    GetExtraServicesUseConditionsResponse,
)


get_extra_service_use_conditions_router_v1 = APIRouter()


@get_extra_service_use_conditions_router_v1.get(
    path='/',
    name='Получение списка условий применения дополнительных услуг',
    description='Возвращает список условий применения дополнительных услуг.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetExtraServicesUseConditionsResponse,
)
async def get_extra_service_use_conditions_endpoint(
    input_query: GetExtraServicesUseConditionsInputQuery = Depends(),
):
    pass
