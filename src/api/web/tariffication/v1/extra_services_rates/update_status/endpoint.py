from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_services_rates.update_status.request import ChangeStatusExtraServicesRateRequest


update_extra_service_status_router_v1 = APIRouter()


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
