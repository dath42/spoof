from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.uom_classifiers.get_uom_classifiers.query import GetUomClassifiersInputQuery
from src.api.web.tariffication.v1.uom_classifiers.get_uom_classifiers.response import GetUomClassifiersResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_uom_classifiers_router_v1 = APIRouter()


@get_uom_classifiers_router_v1.get(
    path='/',
    name='Получение списка классификаторов единиц измерения',
    description='Возвращает список единиц измерения.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetUomClassifiersResponse,
)
async def get_uom_classifiers_endpoint(
    input_query: Annotated[GetUomClassifiersInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
