from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.customs_codes_intrastat.get_customs_codes_intrastat.query import (
    GetCustomsCodesIntrastatInputQuery,
)
from src.api.web.tariffication.v1.customs_codes_intrastat.get_customs_codes_intrastat.response import (
    GetCustomsCodesIntrastatResponse,
)
from src.shared_kernel.adapters.app_pool import AbstractAppPool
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
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
