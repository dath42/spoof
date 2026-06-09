from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.cartographic_polygons.update_cartographic_polygon.request import (
    UpdateCartographicPolygonRequest,
)
from src.users.domain.permissions import PermissionDomainEnum


update_cartographic_polygon_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.cartographic_polygons.rw})),
    ],
)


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
