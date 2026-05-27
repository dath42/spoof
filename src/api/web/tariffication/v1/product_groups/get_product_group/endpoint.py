from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.product_groups.get_product_group.query import GetProductGroupInputQuery
from src.api.web.tariffication.v1.product_groups.get_product_group.response import GetProductGroupSchema


get_product_group_router_v1 = APIRouter()


@get_product_group_router_v1.get(
    path='/{id}',
    name='Получение группы товаров',
    description='Возвращает детальную информацию по группе товаров',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetProductGroupSchema,
)
async def get_product_group_endpoint(
    input_query: GetProductGroupInputQuery = Depends(),
):
    pass
