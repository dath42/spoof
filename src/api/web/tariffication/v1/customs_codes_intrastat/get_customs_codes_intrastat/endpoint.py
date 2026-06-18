from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.customs_codes_intrastat.get_customs_codes_intrastat.query import (
    GetCustomsCodesIntrastatInputQuery,
)
from src.api.web.tariffication.v1.customs_codes_intrastat.get_customs_codes_intrastat.response import (
    GetCustomsCodesIntrastatResponse,
)
from src.users.application.repo.dto import GetSessionRepoOutput


get_customs_codes_intrastat_router_v1 = APIRouter()


@get_customs_codes_intrastat_router_v1.get(
    path='/',
    name='Получение списка таможенных кодов Интрастат',
    description='Возвращает список таможенных кодов Интрастат.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetCustomsCodesIntrastatResponse,
)
async def get_customs_codes_intrastat_endpoint(
    input_query: Annotated[GetCustomsCodesIntrastatInputQuery, Query()],
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
