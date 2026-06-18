from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.sales_regions.get_sales_region_parents.response import GetSalesRegionParentsResponse
from src.users.application.repo.dto import GetSessionRepoOutput


get_sales_region_parents_router_v1 = APIRouter()


@get_sales_region_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры регионов продаж',
    description='Возвращает папочную структуру регионов продаж.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetSalesRegionParentsResponse,
)
async def get_sales_region_parents_endpoint(
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
