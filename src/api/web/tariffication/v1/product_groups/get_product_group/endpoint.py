from typing import TYPE_CHECKING, Annotated, cast

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_product_group.result import GetProductGroupResult
from src.api.web.tariffication.v1.product_groups.get_product_group.query import GetProductGroupInputQuery
from src.api.web.tariffication.v1.product_groups.get_product_group.response import GetProductGroupResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_group.query import GetProductGroupQuery


get_product_group_router_v1 = APIRouter()


@get_product_group_router_v1.get(
    path='/{id}',
    name='Получение группы товаров',
    description='Возвращает детальную информацию по группе товаров',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetProductGroupResponse,
)
async def get_product_group_endpoint(
    input_query: Annotated[GetProductGroupInputQuery, Depends()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query: GetProductGroupQuery = input_query.to_query()
    result = await app_pool[APIApplication].call_query_action(query=query)
    return GetProductGroupResponse.from_result(dto=cast(GetProductGroupResult, result))
