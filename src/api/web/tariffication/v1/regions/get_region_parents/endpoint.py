from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.regions.get_region_parents.response import GetRegionParentsResponse


get_region_parents_router_v1 = APIRouter()


@get_region_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры регионов',
    description='Возвращает папочной структуры регионов.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetRegionParentsResponse,
)
async def get_region_parents_endpoint():
    pass
