from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition.request import (
    CreateExtraServicesUseConditionRequest,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition.response import (
    CreateExtraServicesUseConditionResponse,
)


create_extra_service_use_condition_router_v1 = APIRouter()


@create_extra_service_use_condition_router_v1.post(
    path='/',
    name='Создать условие применения дополнительных услуг',
    description='Возвращает ID условия применения дополнительных услуг',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateExtraServicesUseConditionResponse,
)
async def create_extra_service_use_condition_endpoint(
    input_schema: CreateExtraServicesUseConditionRequest,
):
    pass
