from fastapi import APIRouter

from src.api.web.tariffication.v1.railway_stations.get_railway_station_parents.endpoint import (
    get_railway_station_parents_router_v1,
)
from src.api.web.tariffication.v1.railway_stations.get_railway_stations.endpoint import get_railway_stations_router_v1


railway_stations_router_v1 = APIRouter(prefix='/railway-stations', tags=['railway-stations'])
railway_stations_router_v1.include_router(get_railway_stations_router_v1)
railway_stations_router_v1.include_router(get_railway_station_parents_router_v1)
