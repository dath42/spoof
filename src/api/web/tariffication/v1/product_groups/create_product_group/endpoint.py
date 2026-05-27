from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.product_groups.create_product_group.request import CreateProductGroupRequest
from src.api.web.tariffication.v1.product_groups.create_product_group.response import CreateProductGroupResponse


create_product_group_router_v1 = APIRouter()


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
