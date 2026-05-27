from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.delivery_rates.update_delivery_rate_status.request import (
    ChangeStatusDeliveryRateRequest,
)


update_delivery_rate_status_router_v1 = APIRouter()


@update_delivery_rate_status_router_v1.put(
    path='/status',
    name='Смена статуса Тарифа доставки',
    description='Сменить статус Тарифа доставки',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_status_rate_endpoint(
    input_schema: ChangeStatusDeliveryRateRequest,
):
    pass
