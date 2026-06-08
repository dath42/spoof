from fastapi import APIRouter

from src.api.web.auth.router import auth_router_v1
from src.api.web.tariffication.router import tariffication_router_v1
from src.api.web.users.router import users_router_v1


web_router_v1 = APIRouter(prefix='/v1')

web_router_v1.include_router(auth_router_v1)
web_router_v1.include_router(tariffication_router_v1)
web_router_v1.include_router(users_router_v1)
