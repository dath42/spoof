from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.cartographic_polygons.update_cartographic_polygon_parent.request import (
    UpdateCartographicPolygonParentSchema,
)
from src.users.domain.permissions import PermissionDomainEnum


update_cartographic_polygon_parents_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.cartographic_polygons.rw})),
    ],
)


@update_cartographic_polygon_parents_router_v1.put(
    path='/parents',
    name='Обновление папки для картографических полигонов',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_cartographic_polygon_parents_endpoint(
    input_schema: UpdateCartographicPolygonParentSchema,
):
    pass
