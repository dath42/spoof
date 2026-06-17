from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES, HTTP_404_NOT_FOUND
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_cartographic_polygon.result import GetCartographicPolygonResult
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygon.query import (
    GetCartographicPolygonInputQuery,
)
from src.api.web.tariffication.v1.cartographic_polygons.get_cartographic_polygon.response import (
    GetCartographicPolygonResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_cartographic_polygon.query import GetCartographicPolygonQuery


get_cartographic_polygon_router_v1 = APIRouter()


@get_cartographic_polygon_router_v1.get(
    path='/{id}',
    name='Получение картографического полигона',
    description='Возвращает детальную информацию по картографическому полигону.',
    status_code=status.HTTP_200_OK,
    responses={
        **BASE_EXCEPTIONS_RESPONSES,
        status.HTTP_404_NOT_FOUND: HTTP_404_NOT_FOUND,
    },
    response_model=GetCartographicPolygonResponse,
)
async def get_cartographic_polygon_endpoint(
    input_query: Annotated[GetCartographicPolygonInputQuery, Depends()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query: GetCartographicPolygonQuery = input_query.to_query()
    result: GetCartographicPolygonResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetCartographicPolygonResponse.from_result(dto=result)
