from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.loading_places.get_loading_places.query import (
    GetLoadingPlacesInputQuery,
)
from src.api.web.tariffication.v1.loading_places.get_loading_places.response import (
    GetLoadingPlacesResponse,
)
from src.users.application.repo.dto import GetSessionRepoOutput


get_loading_places_router_v1 = APIRouter()


@get_loading_places_router_v1.get(
    path='/',
    name='Получение списка мест погрузки',
    description='Возвращает список мест погрузки.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetLoadingPlacesResponse,
)
async def get_loading_places_endpoint(
    input_query: Annotated[GetLoadingPlacesInputQuery, Query()],
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
