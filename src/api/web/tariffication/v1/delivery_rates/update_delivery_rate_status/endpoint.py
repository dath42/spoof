from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.delivery_rates.update_delivery_rate_status.request import (
    ChangeStatusDeliveryRateRequest,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.tariffication.application.app import TarifficationApplication
from src.users.domain.permissions import PermissionDomainEnum


update_delivery_rate_status_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.delivery_rates.rw})),
    ],
)


@update_delivery_rate_status_router_v1.put(
    path='/status',
    name='Смена статуса Тарифа доставки',
    description='Сменить статус Тарифа доставки',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_status_rate_endpoint(
    input_schema: ChangeStatusDeliveryRateRequest,
    app_pool: Annotated[AbstractAppPool, Depends()],
):
    await app_pool[TarifficationApplication].call_command_action(cmd=input_schema.to_command())
    return Response(status_code=status.HTTP_200_OK)
