from fastapi import APIRouter

from src.api.web.tariffication.v1.oks.get_oks.endpoint import get_oks_router_v1


oks_router_v1 = APIRouter(prefix='/oks', tags=['oks'])

oks_router_v1.include_router(get_oks_router_v1)
