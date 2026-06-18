from fastapi import APIRouter

from src.api.web.tariffication.v1.organizations.get_organizations.endpoint import get_organizations_router_v1


organizations_router_v1 = APIRouter(prefix='/organizations', tags=['organizations'])

organizations_router_v1.include_router(get_organizations_router_v1)
