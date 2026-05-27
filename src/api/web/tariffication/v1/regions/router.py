from fastapi import APIRouter

from src.api.web.tariffication.v1.regions.get_region_parents.endpoint import get_region_parents_router_v1
from src.api.web.tariffication.v1.regions.get_regions.endpoint import get_regions_router_v1


regions_router_v1 = APIRouter(prefix='/regions', tags=['regions'])

regions_router_v1.include_router(get_regions_router_v1)
regions_router_v1.include_router(get_region_parents_router_v1)
