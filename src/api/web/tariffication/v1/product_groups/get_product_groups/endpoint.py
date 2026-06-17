from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.product_groups.get_product_groups.query import GetProductGroupsInputQuery
from src.api.web.tariffication.v1.product_groups.get_product_groups.response import GetProductGroupsResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_groups.query import GetProductGroupsQuery
    from src.api.web.tariffication.application.actions.get_product_groups.result import GetProductGroupsResult


get_product_groups_router_v1 = APIRouter()


@get_product_groups_router_v1.get(
    path='/',
    name='Получение списка групп товаров',
    description='Возвращает список групп товаров.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetProductGroupsResponse,
)
async def get_product_groups_endpoint(
    input_query: Annotated[GetProductGroupsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query: GetProductGroupsQuery = input_query.to_query()
    result: GetProductGroupsResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetProductGroupsResponse.from_result(dto=result)
