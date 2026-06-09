from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon.request import (
    CreateCartographicPolygonRequest,
)
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon.response import (
    CreateCartographicPolygonResponse,
)
from src.users.domain.permissions import PermissionDomainEnum


create_cartographic_polygon_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.cartographic_polygons.rw})),
    ],
)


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
