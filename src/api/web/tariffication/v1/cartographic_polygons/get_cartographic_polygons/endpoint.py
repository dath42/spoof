from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygons.query import (
    GetCartographicPolygonsInputQuery,
)
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygons.response import (
    GetCartographicPolygonsResponse,
)


get_cartographic_polygons_router_v1 = APIRouter()


@get_cartographic_polygons_router_v1.get(
    path='/',
    name='Получение списка картографических полигонов',
    description='Возвращает список картографических полигонов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetCartographicPolygonsResponse,
)
async def get_cartographic_polygons_endpoint(
    input_query: GetCartographicPolygonsInputQuery = Depends(),
):
    pass
