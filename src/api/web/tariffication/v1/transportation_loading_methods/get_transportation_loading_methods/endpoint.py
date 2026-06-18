from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.transportation_loading_methods.get_transportation_loading_methods.query import (
    GetTransportationLoadingMethodsInputQuery,
)
from src.api.web.tariffication.v1.transportation_loading_methods.get_transportation_loading_methods.response import (
    GetTransportationLoadingMethodsResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_transportation_loading_methods_router_v1 = APIRouter()


@get_transportation_loading_methods_router_v1.get(
    path='/',
    name='Получение списка способов загрузки транспорта',
    description='Возвращает список способов загрузки транспорта.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetTransportationLoadingMethodsResponse,
)
async def get_transportation_loading_methods_endpoint(
    input_query: Annotated[GetTransportationLoadingMethodsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
