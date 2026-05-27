from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rate.query import GetDeliveryRateWebInputQuery
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rate.response import GetDeliveryRateResponse


get_delivery_rate_router_v1 = APIRouter()


@get_delivery_rate_router_v1.get(
    path='/{id}',
    name='Получение Тарифа доставки',
    description='Возвращает Тариф доставки',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetDeliveryRateResponse,
)
async def get_rate_endpoint(
    input_query: GetDeliveryRateWebInputQuery = Depends(),
):
    pass
