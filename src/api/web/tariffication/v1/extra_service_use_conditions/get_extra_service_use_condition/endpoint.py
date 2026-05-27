from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_condition.query import (
    GetExtraServicesUseConditionInputQuery,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_condition.response import (
    GetExtraServicesUseConditionSchema,
)


get_extra_service_use_condition_router_v1 = APIRouter()


@get_extra_service_use_condition_router_v1.get(
    path='/{id}',
    name='Получение условия применения дополнительных услуг',
    description='Возвращает условие применения дополнительных услуг по идентификатору',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetExtraServicesUseConditionSchema,
)
async def get_extra_service_use_condition_endpoint(
    input_query: GetExtraServicesUseConditionInputQuery = Depends(),
):
    pass
