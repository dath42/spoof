from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session, required_permissions
from src.api.web.tariffication.v1.delivery_rates.update_delivery_rate.request import UpdateDeliveryRateRequest
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.tariffication.application.app import TarifficationApplication
from src.users.application.repo.dto import GetSessionRepoOutput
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
async def update_delivery_rate_endpoint(
    input_schema: UpdateDeliveryRateRequest,
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    await app_pool[TarifficationApplication].call_command_action(cmd=input_schema.to_command())
    return Response(status_code=status.HTTP_200_OK)
