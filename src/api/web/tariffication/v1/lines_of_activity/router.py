from fastapi import APIRouter

from src.api.web.tariffication.v1.lines_of_activity.get_lines_of_activity.endpoint import (
    get_lines_of_activity_router_v1,
)


lines_of_activity_router_v1 = APIRouter(
    prefix='/lines-of-activity',
    tags=['lines-of-activity'],
)

lines_of_activity_router_v1.include_router(get_lines_of_activity_router_v1)
