from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.extra_services_rates.update_status.request import ChangeStatusExtraServicesRateRequest
from src.users.domain.permissions import PermissionDomainEnum


update_extra_service_status_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.extra_services_rates.rw})),
    ],
)


@update_extra_service_status_router_v1.put(
    path='/status',
    name='Изменить статус дополнительной услуги',
    description='Изменяет статус дополнительной услуги',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_status_extra_service_endpoint(
    input_schema: ChangeStatusExtraServicesRateRequest,
):
    pass
