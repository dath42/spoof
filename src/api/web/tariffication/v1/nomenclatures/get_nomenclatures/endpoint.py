from typing import Annotated

from fastapi import APIRouter, Query, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.tariffication.v1.nomenclatures.get_nomenclatures.query import GetNomenclaturesInputQuery
from src.api.web.tariffication.v1.nomenclatures.get_nomenclatures.response import GetNomenclaturesResponse


get_nomenclatures_router_v1 = APIRouter()


@get_nomenclatures_router_v1.get(
    path='/',
    name='Получение списка номенклатур',
    description='Возвращает список номенклатур по родителю с опциональной фильтрацией по строке поиска.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetNomenclaturesResponse,
)
async def get_nomenclatures_endpoint(
    input_query: Annotated[GetNomenclaturesInputQuery, Query()],
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
):
    query = input_query.to_query()
    result = await app_pool[APIApplication].call_query_action(query=query)
    return GetNomenclaturesResponse.from_result(result)
