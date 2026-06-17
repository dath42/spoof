from typing import Annotated

from fastapi import APIRouter, Query, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.delivery_rates.suggest_direction_costs.query import (
    SuggestDirectionCostsWebInputQuery,
)
from src.api.web.tariffication.v1.delivery_rates.suggest_direction_costs.response import SuggestDirectionCostsResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


suggest_direction_costs_router_v1 = APIRouter()


@suggest_direction_costs_router_v1.get(
    path='/suggest-direction-costs',
    name='Подбор стоимостей по направлению',
    description='Возвращает список стоимостей по направлению, подходящих под параметры запроса',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=SuggestDirectionCostsResponse,
)
async def suggest_direction_costs_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    input_query: Annotated[SuggestDirectionCostsWebInputQuery, Query()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
) -> SuggestDirectionCostsResponse:
    result = await app_pool[APIApplication].call_query_action(query=input_query.to_query())
    return SuggestDirectionCostsResponse.from_result(result=result)
