from fastapi import APIRouter

from src.api.web.users.v1.get_profile.endpoint import get_user_profile_router_v1


users_router_v1 = APIRouter(prefix='/users')

users_router_v1.include_router(get_user_profile_router_v1)
