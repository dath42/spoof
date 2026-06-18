from fastapi import APIRouter

from src.api.web.tariffication.v1.loading_places.get_loading_places.endpoint import (
    get_loading_places_router_v1,
)


loading_places_router_v1 = APIRouter(prefix='/loading-places', tags=['loading_places'])

loading_places_router_v1.include_router(get_loading_places_router_v1)
