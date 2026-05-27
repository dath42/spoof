from fastapi import APIRouter

from src.api.web.auth.v1.login.endpoint import login_router
from src.api.web.auth.v1.logout.endpoint import logout_router
from src.api.web.auth.v1.refresh.endpoint import refresh_router


auth_router_v1 = APIRouter(prefix='/auth')

auth_router_v1.include_router(login_router)
auth_router_v1.include_router(refresh_router)
auth_router_v1.include_router(logout_router)
