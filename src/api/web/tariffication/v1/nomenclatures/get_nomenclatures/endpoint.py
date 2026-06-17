from typing import Annotated

from fastapi import APIRouter, Query, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.nomenclatures.get_nomenclatures.query import GetNomenclaturesInputQuery
from src.api.web.tariffication.v1.nomenclatures.get_nomenclatures.response import GetNomenclaturesResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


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
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    query = input_query.to_query()
    result = await app_pool[APIApplication].call_query_action(query=query)
    return GetNomenclaturesResponse.from_result(result)
