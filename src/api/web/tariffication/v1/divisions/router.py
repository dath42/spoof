from fastapi import APIRouter

from src.api.web.tariffication.v1.divisions.get_divisions.endpoint import get_divisions_router_v1


divisions_router_v1 = APIRouter(prefix='/divisions', tags=['divisions'])

divisions_router_v1.include_router(get_divisions_router_v1)
