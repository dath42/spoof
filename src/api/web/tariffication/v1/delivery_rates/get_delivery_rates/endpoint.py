from typing import Annotated

from fastapi import APIRouter, Query, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rates.query import GetDeliveryRatesWebInputQuery
from src.api.web.tariffication.v1.delivery_rates.get_delivery_rates.response import GetDeliveryRatesWebResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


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
    app_pool: Annotated[AbstractAppPool, Depends()],
    input_query: Annotated[GetDeliveryRatesWebInputQuery, Query()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
) -> GetDeliveryRatesWebResponse:
    result = await app_pool[APIApplication].call_query_action(query=input_query.to_query())
    return GetDeliveryRatesWebResponse.from_result(result)
