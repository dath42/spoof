from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition.request import (
    CreateExtraServicesUseConditionRequest,
)
from src.api.web.tariffication.v1.extra_service_use_conditions.create_extra_service_use_condition.response import (
    CreateExtraServicesUseConditionResponse,
)
from src.users.domain.permissions import PermissionDomainEnum


create_extra_service_use_condition_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.extra_services_use_conditions.rw})),
    ],
)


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
