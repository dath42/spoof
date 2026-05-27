from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_condition_parents.query import (
    GetExtraServicesUseConditionParentsInputQuery,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.get_extra_service_use_condition_parents.response import (
    GetExtraServicesUseConditionParentsResponse,
)


get_extra_service_use_condition_parents_router_v1 = APIRouter()


@get_extra_service_use_condition_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры условий применения дополнительных услуг',
    description='Возвращает папочную структуру условий применения дополнительных услуг.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetExtraServicesUseConditionParentsResponse,
)
async def get_extra_service_use_condition_parents_endpoint(
    input_query: GetExtraServicesUseConditionParentsInputQuery = Depends(),
):
    pass
