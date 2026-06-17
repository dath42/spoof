from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from fastapi import APIRouter, Depends, status

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_product_group_parents.query import GetProductGroupParentsQuery
from src.api.web.tariffication.v1.product_groups.get_product_group_parents.response import (
    GetProductGroupParentsResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


if TYPE_CHECKING:
    from src.api.web.tariffication.application.actions.get_product_group_parents.result import (
        GetProductGroupParentsResult,
    )


get_product_group_parents_router_v1 = APIRouter()


@get_product_group_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры групп товаров',
    description='Возвращает папочную структуру групп товаров.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetProductGroupParentsResponse,
)
async def get_product_group_parents_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    result: GetProductGroupParentsResult = await app_pool[APIApplication].call_query_action(
        query=GetProductGroupParentsQuery(),
    )
    return GetProductGroupParentsResponse.from_result(dto=result)
