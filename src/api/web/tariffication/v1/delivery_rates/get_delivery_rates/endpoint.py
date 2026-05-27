from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rates.query import GetDeliveryRatesWebInputQuery
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rates.response import GetDeliveryRatesWebResponse


get_delivery_rates_router_v1 = APIRouter()


@get_delivery_rates_router_v1.get(
    path='/',
    name='Получение списка Тарифов доставки',
    description='Возвращает список Тарифов доставки',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetDeliveryRatesWebResponse,
)
async def get_rates_endpoint(
    input_query: GetDeliveryRatesWebInputQuery = Depends(),
):
    pass
