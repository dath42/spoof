from fastapi import APIRouter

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


cartographic_polygons_router_v1 = APIRouter(prefix='/cartographic-polygons', tags=['cartographic_polygons'])

cartographic_polygons_router_v1.include_router(create_cartographic_polygon_router_v1)
cartographic_polygons_router_v1.include_router(create_cartographic_polygon_parents_router_v1)
cartographic_polygons_router_v1.include_router(get_cartographic_polygons_router_v1)
cartographic_polygons_router_v1.include_router(get_cartographic_polygon_parents_router_v1)
cartographic_polygons_router_v1.include_router(get_cartographic_polygon_router_v1)
cartographic_polygons_router_v1.include_router(update_cartographic_polygon_router_v1)
cartographic_polygons_router_v1.include_router(update_cartographic_polygon_parents_router_v1)
