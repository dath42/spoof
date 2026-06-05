from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon.request import (
    CreateCartographicPolygonRequest,
)
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon.response import (
    CreateCartographicPolygonResponse,
)


create_cartographic_polygon_router_v1 = APIRouter()


@create_cartographic_polygon_router_v1.post(
    path='/',
    name='Создание картографического полигона',
    description='Создает картографический полигон.',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateCartographicPolygonResponse,
)
async def create_cartographic_polygon_endpoint(
    input_schema: CreateCartographicPolygonRequest,
):
    pass
