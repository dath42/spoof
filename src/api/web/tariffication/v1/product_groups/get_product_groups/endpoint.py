from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.product_groups.get_product_groups.query import GetProductGroupsInputQuery
from src.api.web.tariffication.v1.product_groups.get_product_groups.response import GetProductGroupsResponse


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
    input_query: GetProductGroupsInputQuery = Depends(),
):
    pass
