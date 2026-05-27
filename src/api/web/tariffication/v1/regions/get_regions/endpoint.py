from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.regions.get_regions.query import GetRegionsInputQuery
from src.api.web.tariffication.v1.regions.get_regions.response import GetRegionsResponse


get_regions_router_v1 = APIRouter()


@get_regions_router_v1.get(
    path='/',
    name='Получение списка регионов',
    description='Возвращает список регионов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetRegionsResponse,
)
async def get_regions_endpoint(
    input_query: GetRegionsInputQuery = Depends(),
):
    pass
