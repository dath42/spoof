from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.delivery_rates.update_delivery_rate.request import UpdateDeliveryRateRequest
from src.users.domain.permissions import PermissionDomainEnum


update_delivery_rate_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.delivery_rates.rw})),
    ],
)


@update_delivery_rate_router_v1.put(
    path='/',
    name='Обновить Тариф доставки',
    description='Обновляет Тариф доставки',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_rate_endpoint(
    input_schema: UpdateDeliveryRateRequest,
):
    pass
