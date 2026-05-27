from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.extra_services_rates.create_extra_service.request import (
    CreateExtraServicesRateRequest,
)
from src.api.web.tariffication.v1.extra_services_rates.create_extra_service.response import (
    CreateExtraServicesRateResponse,
)


create_extra_service_router_v1 = APIRouter()


@create_extra_service_router_v1.post(
    path='/',
    name='Создание Тарифа дополнительных услуг',
    description='Создает Тариф дополнительных услуг и возвращает его идентификатор',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateExtraServicesRateResponse,
)
async def create_extra_service_endpoint(
    input_schema: CreateExtraServicesRateRequest,
):
    pass
