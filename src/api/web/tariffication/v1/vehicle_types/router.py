from fastapi import APIRouter

from src.api.web.tariffication.v1.vehicle_types.get_vehicle_types.endpoint import get_vehicle_types_router_v1


vehicle_types_router_v1 = APIRouter(prefix='/vehicle-types', tags=['vehicle_types'])

vehicle_types_router_v1.include_router(get_vehicle_types_router_v1)
