from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.country_classifiers.get_country_classifiers.query import (
    GetCountryClassifiersInputQuery,
)
from src.api.web.tariffication.v1.country_classifiers.get_country_classifiers.response import (
    GetCountryClassifiersResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_country_classifiers_router_v1 = APIRouter()


@get_country_classifiers_router_v1.get(
    path='/',
    name='Получение списка классификаторов стран мира',
    description='Возвращает список стран.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetCountryClassifiersResponse,
)
async def get_country_classifiers_endpoint(
    input_query: Annotated[GetCountryClassifiersInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
