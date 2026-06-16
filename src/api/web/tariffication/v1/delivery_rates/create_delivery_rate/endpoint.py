from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session, required_permissions
from src.api.web.tariffication.v1.delivery_rates.create_delivery_rate.request import CreateDeliveryRateRequest
from src.api.web.tariffication.v1.delivery_rates.create_delivery_rate.response import CreateDeliveryRateResponse
from src.tariffication.application.app import TarifficationApplication
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.permissions import PermissionDomainEnum


create_delivery_rate_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.delivery_rates.rw})),
    ],
)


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
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    # TODO: добавить получение пользователя
    result = await app_pool[TarifficationApplication].call_command_action(cmd=input_schema.to_command(user_id=1))
    return CreateDeliveryRateResponse.from_result(dto=result)
