from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.product_groups.create_product_group_parent.request import (
    CreateProductGroupParentSchema,
)
from src.api.web.tariffication.v1.product_groups.create_product_group_parent.response import (
    CreateProductGroupParentResponse,
)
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
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateProductGroupParentResponse,
)
async def create_product_group_parents_endpoint(
    input_schema: CreateProductGroupParentSchema,
):
    pass
