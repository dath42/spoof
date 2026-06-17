from typing import Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES, HTTP_404_NOT_FOUND
from src.api.session import get_user_session
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rate.query import GetDeliveryRateWebInputQuery
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rate.response import GetDeliveryRateResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_delivery_rate_router_v1 = APIRouter()


@get_delivery_rate_router_v1.get(
    path='/{id}',
    name='Получение Тарифа доставки',
    description='Возвращает Тариф доставки',
    status_code=status.HTTP_200_OK,
    responses={
        **BASE_EXCEPTIONS_RESPONSES,
        status.HTTP_404_NOT_FOUND: HTTP_404_NOT_FOUND,
    },
    response_model=GetDeliveryRateResponse,
)
async def get_delivery_rate_endpoint(
    input_query: Annotated[GetDeliveryRateWebInputQuery, Depends()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
) -> GetDeliveryRateResponse:
    result = await app_pool[APIApplication].call_query_action(query=input_query.to_query())
    return GetDeliveryRateResponse.from_result(result=result)
