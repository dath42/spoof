from fastapi import APIRouter

from src.api.web.tariffication.v1.transportation_loading_methods.get_transportation_loading_methods.endpoint import (
    get_transportation_loading_methods_router_v1,
)


transportation_loading_methods_router_v1 = APIRouter(
    prefix='/transportation-loading-methods',
    tags=['transportation_loading_methods'],
)

transportation_loading_methods_router_v1.include_router(get_transportation_loading_methods_router_v1)
