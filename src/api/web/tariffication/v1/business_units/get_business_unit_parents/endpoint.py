from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.business_units.get_business_unit_parents.response import (
    GetBusinessUnitParentsResponse,
)
from src.users.application.repo.dto import GetSessionRepoOutput


get_business_unit_parents_router_v1 = APIRouter()


@get_business_unit_parents_router_v1.get(
    path='/parents',
    name='Получение папочной структуры бизнес-единиц',
    description='Возвращает папочную структуру бизнес-единиц.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetBusinessUnitParentsResponse,
)
async def get_business_unit_parents_endpoint(
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
