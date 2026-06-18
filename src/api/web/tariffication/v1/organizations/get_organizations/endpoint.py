from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.tariffication.v1.organizations.get_organizations.query import GetOrganizationsInputQuery
from src.api.web.tariffication.v1.organizations.get_organizations.response import GetOrganizationsResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_organizations_router_v1 = APIRouter()


@get_organizations_router_v1.get(
    path='/',
    name='Получение списка организаций',
    description='Возвращает список организаций.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
    response_model=GetOrganizationsResponse,
)
async def get_organizations_endpoint(
    input_query: Annotated[GetOrganizationsInputQuery, Query()],
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
):
    pass
