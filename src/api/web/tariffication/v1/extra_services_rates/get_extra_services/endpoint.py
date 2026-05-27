from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_services_rates.get_extra_services.query import GetExtraServicesRatesInputQuery
from src.api.web.tariffication.v1.extra_services_rates.get_extra_services.response import GetExtraServicesRatesResponse


get_extra_services_router_v1 = APIRouter()


@get_extra_services_router_v1.get(
    path='/',
    name='Получение списка Тарифов дополнительных услуг',
    description='Возвращает список Тарифов дополнительных услуг',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetExtraServicesRatesResponse,
)
async def get_extra_services_endpoint(
    input_query: GetExtraServicesRatesInputQuery = Depends(),
):
    pass
