from fastapi import APIRouter, status
from fastapi.params import Depends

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
    input_query: GetNomenclaturesInputQuery = Depends(),
):
    pass
