from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, Depends, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_region_parents.query import GetRegionParentsQuery
from src.api.web.tariffication.v1.regions.get_region_parents.response import GetRegionParentsResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_region_parents.result import GetRegionParentsResult


get_region_parents_router_v1 = APIRouter()


@get_region_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры регионов',
    description='Возвращает папочную структуру регионов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetRegionParentsResponse,
)
async def get_region_parents_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    result: GetRegionParentsResult = await app_pool[APIApplication].call_query_action(query=GetRegionParentsQuery())
    return GetRegionParentsResponse.from_result(dto=result)
