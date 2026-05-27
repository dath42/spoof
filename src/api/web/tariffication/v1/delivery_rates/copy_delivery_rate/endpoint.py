from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.delivery_rates.copy_delivery_rate.request import CopyDeliveryRateRequest
from src.api.web.tariffication.v1.delivery_rates.copy_delivery_rate.response import CopyDeliveryRateResponse


copy_delivery_rate_router_v1 = APIRouter()


@copy_delivery_rate_router_v1.post(
    path='/copy',
    name='Копирование Тарифа доставки',
    description='Копирует Тариф доставки',
    response_description='ID новой сущности, скопированной с переданной',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CopyDeliveryRateResponse,
)
async def copy_rate_endpoint(
    input_schema: CopyDeliveryRateRequest,
):
    pass
