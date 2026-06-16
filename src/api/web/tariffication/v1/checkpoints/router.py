from fastapi import APIRouter

from src.api.web.tariffication.v1.checkpoints.get_checkpoints.endpoint import get_checkpoints_router_v1


checkpoints_router_v1 = APIRouter(prefix='/checkpoints', tags=['checkpoints'])

checkpoints_router_v1.include_router(get_checkpoints_router_v1)
