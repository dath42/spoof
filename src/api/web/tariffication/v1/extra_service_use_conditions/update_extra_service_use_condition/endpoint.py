from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.extra_service_use_conditions.update_extra_service_use_condition.request import (
    UpdateExtraServicesUseConditionRequest,
)
from src.users.domain.permissions import PermissionDomainEnum


update_extra_service_use_condition_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.extra_services_use_conditions.rw})),
    ],
)


@update_extra_service_use_condition_router_v1.put(
    path='/',
    name='Обновить условие применения дополнительных услуг',
    description='Обновляет условие применения дополнительных услуг',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_extra_service_use_condition_endpoint(
    input_schema: UpdateExtraServicesUseConditionRequest,
):
    pass
