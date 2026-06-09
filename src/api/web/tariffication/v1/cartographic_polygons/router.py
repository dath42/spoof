from fastapi import APIRouter, Depends

from src.api.session import required_permissions
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon.endpoint import (
    create_cartographic_polygon_router_v1,
)
from src.api.web.tariffication.v1.cartographic_polygons.create_cartographic_polygon_parent.endpoint import (
    create_cartographic_polygon_parents_router_v1,
)
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygon.endpoint import (
    get_cartographic_polygon_router_v1,
)
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygon_parents.endpoint import (
    get_cartographic_polygon_parents_router_v1,
)
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygons.endpoint import (
    get_cartographic_polygons_router_v1,
)
from src.api.web.tariffication.v1.cartographic_polygons.update_cartographic_polygon.endpoint import (
    update_cartographic_polygon_router_v1,
)
from src.api.web.tariffication.v1.cartographic_polygons.update_cartographic_polygon_parent.endpoint import (
    update_cartographic_polygon_parents_router_v1,
)
from src.users.domain.permissions import PermissionDomainEnum


cartographic_polygons_router_v1 = APIRouter(
    prefix='/cartographic-polygons',
    tags=['cartographic_polygons'],
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.cartographic_polygons.ro})),
    ],
)

cartographic_polygons_router_v1.include_router(create_cartographic_polygon_router_v1)
cartographic_polygons_router_v1.include_router(create_cartographic_polygon_parents_router_v1)
cartographic_polygons_router_v1.include_router(get_cartographic_polygons_router_v1)
cartographic_polygons_router_v1.include_router(get_cartographic_polygon_parents_router_v1)
cartographic_polygons_router_v1.include_router(get_cartographic_polygon_router_v1)
cartographic_polygons_router_v1.include_router(update_cartographic_polygon_router_v1)
cartographic_polygons_router_v1.include_router(update_cartographic_polygon_parents_router_v1)
