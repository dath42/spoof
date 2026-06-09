from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.delivery_rates.copy_delivery_rate.request import CopyDeliveryRateRequest
from src.api.web.tariffication.v1.delivery_rates.copy_delivery_rate.response import CopyDeliveryRateResponse
from src.users.domain.permissions import PermissionDomainEnum


copy_delivery_rate_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.delivery_rates.rw})),
    ],
)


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
