from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import required_permissions
from src.api.web.tariffication.v1.product_groups.create_product_group.request import CreateProductGroupRequest
from src.api.web.tariffication.v1.product_groups.create_product_group.response import CreateProductGroupResponse
from src.users.domain.permissions import PermissionDomainEnum


create_product_group_router_v1 = APIRouter(
    dependencies=[
        Depends(required_permissions({PermissionDomainEnum.tariffication.product_groups.rw})),
    ],
)


@create_product_group_router_v1.post(
    path='/',
    name='Создать группу товаров',
    description='Возвращает идентификатор созданной группы товаров',
    status_code=status.HTTP_201_CREATED,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=CreateProductGroupResponse,
)
async def create_product_group_endpoint(
    input_schema: CreateProductGroupRequest,
):
    pass
