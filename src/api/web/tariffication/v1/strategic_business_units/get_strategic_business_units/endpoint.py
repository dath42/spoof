from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.strategic_business_units.get_strategic_business_units.query import (
    GetStrategicBusinessUnitsInputQuery,
)
from src.api.web.tariffication.v1.strategic_business_units.get_strategic_business_units.response import (
    GetStrategicBusinessUnitsResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_strategic_business_units_router_v1 = APIRouter()


@get_strategic_business_units_router_v1.get(
    path='/',
    name='Получение списка стратегических бизнес-единиц',
    description='Возвращает список стратегических бизнес-единиц.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetStrategicBusinessUnitsResponse,
)
async def get_strategic_business_units_endpoint(
    input_query: Annotated[GetStrategicBusinessUnitsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
