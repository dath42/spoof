from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.product_groups.get_product_group_parents.query import (
    GetProductGroupParentsInputQuery,
)
from src.api.web.tariffication.v1.product_groups.get_product_group_parents.response import (
    GetProductGroupParentsResponse,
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
    input_query: GetProductGroupParentsInputQuery = Depends(),
):
    pass
