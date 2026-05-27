from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.delivery_rates.create_delivery_rate.request import CreateDeliveryRateRequest
from src.api.web.tariffication.v1.delivery_rates.create_delivery_rate.response import CreateDeliveryRateResponse


create_delivery_rate_router_v1 = APIRouter()


@create_delivery_rate_router_v1.post(
    path='/',
    name='Создание Тарифа доставки',
    description='Создает Тариф доставки',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateDeliveryRateResponse,
)
async def create_rate_endpoint(
    input_schema: CreateDeliveryRateRequest,
):
    pass
