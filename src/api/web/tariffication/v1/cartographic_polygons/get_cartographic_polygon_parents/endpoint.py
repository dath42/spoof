from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_cartographic_polygon_parents.query import (
    GetCartographicPolygonParentsQuery,
)
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygon_parents.response import (
    GetCartographicPolygonParentsResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygon_parents.result import (
        GetCartographicPolygonParentsResult,
    )


get_cartographic_polygon_parents_router_v1 = APIRouter()


@get_cartographic_polygon_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры картографических полигонов',
    description='Возвращает папочную структуру картографических полигонов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetCartographicPolygonParentsResponse,
)
async def get_cartographic_polygon_parents_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
) -> GetCartographicPolygonParentsResponse:
    result: GetCartographicPolygonParentsResult = await app_pool[APIApplication].call_query_action(
        query=GetCartographicPolygonParentsQuery(),
    )
    return GetCartographicPolygonParentsResponse.from_result(dto=result)
