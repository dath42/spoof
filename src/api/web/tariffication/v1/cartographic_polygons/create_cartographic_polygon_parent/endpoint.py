from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon_parent.request import (
    CreateCartographicPolygonParentRequest,
)
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon_parent.response import (
    CreateCartographicPolygonParentResponse,
)
from src.users.domain.permissions import PermissionDomainEnum


create_cartographic_polygon_parents_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.cartographic_polygons.rw})),
    ],
)


@create_cartographic_polygon_parents_router_v1.post(
    path='/parents',
    name='Создание папки для картографических полигонов',
    description='Возвращает созданную папку для картографических полигонов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateCartographicPolygonParentResponse,
)
async def create_cartographic_polygon_parents_endpoint(
    input_schema: CreateCartographicPolygonParentRequest,
):
    pass
