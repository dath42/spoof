from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.cartographic_polygons.update_cartographic_polygon.request import (
    UpdateCartographicPolygonRequest,
)


update_cartographic_polygon_router_v1 = APIRouter()


@update_cartographic_polygon_router_v1.put(
    path='/',
    name='Обновление картографического полигона',
    description='Обновляет картографический полигон.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_cartographic_polygon_endpoint(
    input_schema: UpdateCartographicPolygonRequest,
):
    pass
