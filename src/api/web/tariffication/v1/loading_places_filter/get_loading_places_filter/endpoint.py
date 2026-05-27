from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.loading_places_filter.get_loading_places_filter.query import (
    GetLoadingPlacesFilterInputQuery,
)
from src.api.web.tariffication.v1.loading_places_filter.get_loading_places_filter.response import (
    GetLoadingPlacesFilterResponse,
)


get_loading_places_filter_router_v1 = APIRouter()


@get_loading_places_filter_router_v1.get(
    path='/',
    name='Получение мест погрузки для фильтрации',
    description='Возвращает список мест погрузки для фильтрации',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetLoadingPlacesFilterResponse,
)
async def get_loading_places_filter_endpoint(
    input_query: GetLoadingPlacesFilterInputQuery = Depends(),
):
    pass
