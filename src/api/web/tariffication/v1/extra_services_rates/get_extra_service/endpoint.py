from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_services_rates.get_extra_service.query import GetExtraServicesRateInputQuery
from src.api.web.tariffication.v1.extra_services_rates.get_extra_service.response import GetExtraServicesRateResponse


get_extra_service_router_v1 = APIRouter()


@get_extra_service_router_v1.get(
    path='/{id}',
    name='Получение Тарифа дополнительных услуг',
    description='Возвращает Тариф дополнительных услуг по идентификатору',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetExtraServicesRateResponse,
)
async def get_extra_service_endpoint(
    input_query: GetExtraServicesRateInputQuery = Depends(),
):
    pass
