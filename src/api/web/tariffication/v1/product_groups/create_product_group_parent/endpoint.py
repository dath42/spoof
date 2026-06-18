from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session, required_permissions
from src.api.web.tariffication.v1.product_groups.create_product_group_parent.request import (
    CreateProductGroupParentSchema,
)
from src.api.web.tariffication.v1.product_groups.create_product_group_parent.response import (
    CreateProductGroupParentResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.tariffication.application.app import TarifficationApplication
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.permissions import PermissionDomainEnum


create_product_group_parents_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.product_groups.rw})),
    ],
)


@create_product_group_parents_router_v1.post(
    path='/parents',
    name='Создание папки для групп товаров',
    description='Возвращает созданную папку для групп товаров.',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateProductGroupParentResponse,
)
async def create_product_group_parents_endpoint(
    input_schema: CreateProductGroupParentSchema,
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    result = await app_pool[TarifficationApplication].call_command_action(
        cmd=input_schema.to_command(),
    )
    return CreateProductGroupParentResponse.from_result(dto=result)
