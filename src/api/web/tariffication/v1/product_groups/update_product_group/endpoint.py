from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.product_groups.update_product_group.request import UpdateProductGroupRequest


update_product_group_router_v1 = APIRouter()


@update_product_group_router_v1.put(
    path='/',
    name='Обновить группу товаров',
    description='Обновляет группу товаров',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def update_product_group_endpoint(
    input_schema: UpdateProductGroupRequest,
):
    pass
