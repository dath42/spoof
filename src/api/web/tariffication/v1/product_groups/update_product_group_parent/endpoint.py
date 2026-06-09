from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.product_groups.update_product_group_parent.request import (
    UpdateProductGroupParentSchema,
)
from src.users.domain.permissions import PermissionDomainEnum


update_product_group_parents_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.product_groups.rw})),
    ],
)


@update_product_group_parents_router_v1.put(
    path='/parents',
    name='Обновление папки для групп товаров',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_product_group_parents_endpoint(
    input_schema: UpdateProductGroupParentSchema,
):
    pass
