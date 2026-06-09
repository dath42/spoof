from typing import Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.application.actions.get_nomenclature_parents.query import GetNomenclatureParentsQuery
from src.api.web.tariffication.v1.nomenclatures.get_nomenclature_parents.response import (
    GetNomenclatureParentsResponse,
)
from src.users.application.repo.dto import GetSessionRepoOutput


get_nomenclature_parents_router_v1 = APIRouter()


@get_nomenclature_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры номенклатур',
    description='Возвращает папочную структуру номенклатур.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetNomenclatureParentsResponse,
)
async def get_nomenclature_parents_endpoint(
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
) -> GetNomenclatureParentsResponse:
    result = await app_pool[APIApplication].call_query_action(query=GetNomenclatureParentsQuery())
    return GetNomenclatureParentsResponse.from_result(result)
