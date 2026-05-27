from fastapi import APIRouter

from src.api.web.tariffication.v1.loading_places_filter.get_loading_places_filter.endpoint import (
    get_loading_places_filter_router_v1,
)


loading_places_filter_router_v1 = APIRouter(prefix='/loading-places-filter', tags=['loading_places_filter'])

loading_places_filter_router_v1.include_router(get_loading_places_filter_router_v1)
