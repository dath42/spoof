from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygons.query import (
    GetCartographicPolygonsInputQuery,
)
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygons.response import (
    GetCartographicPolygonsResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygons.query import (
        GetCartographicPolygonsQuery,
    )
    from src.api.web.tariffication.application.actions.get_cartographic_polygons.result import (
        GetCartographicPolygonsResult,
    )


get_cartographic_polygons_router_v1 = APIRouter()


@get_cartographic_polygons_router_v1.get(
    path='/',
    name='Получение списка картографических полигонов',
    description='Возвращает список картографических полигонов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetCartographicPolygonsResponse,
)
async def get_cartographic_polygons_endpoint(
    input_query: Annotated[GetCartographicPolygonsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query: GetCartographicPolygonsQuery = input_query.to_query()
    result: GetCartographicPolygonsResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetCartographicPolygonsResponse.from_result(dto=result)
