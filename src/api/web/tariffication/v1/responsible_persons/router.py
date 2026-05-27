from fastapi import APIRouter

from src.api.web.tariffication.v1.responsible_persons.get_responsible_persons.endpoint import (
    get_responsible_persons_router_v1,
)


responsible_persons_router_v1 = APIRouter(prefix='/responsible-persons', tags=['responsible_persons'])

responsible_persons_router_v1.include_router(get_responsible_persons_router_v1)
