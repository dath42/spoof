from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, status
from fastapi.params import Depends

from src.api.app import APIApplication
from src.api.responses import BASE_EXCEPTIONS_RESPONSES, HTTP_404_NOT_FOUND
from src.api.session import get_user_session
from src.api.web.users.application.actions.get_profile.query import GetUserProfileQuery
from src.api.web.users.application.actions.get_profile.result import GetUserProfileResult
from src.api.web.users.v1.get_profile.response import GetUserProfileWebResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.repo.dto import GetSessionRepoOutput


get_user_profile_router_v1 = APIRouter()


@get_user_profile_router_v1.get(
    path='/profile',
    name='Получение профиля пользователя',
    description='Возвращает детальную информацию о пользователе.',
    status_code=status.HTTP_200_OK,
    responses={
        **BASE_EXCEPTIONS_RESPONSES,
        status.HTTP_404_NOT_FOUND: HTTP_404_NOT_FOUND,
    },
    response_model=GetUserProfileWebResponse,
)
async def get_user_profile_endpoint(
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
    app_pool: Annotated[AbstractAppPool, Depends()],
) -> GetUserProfileWebResponse:
    query = GetUserProfileQuery(user_id=session.user_id)
    result: GetUserProfileResult = await app_pool[APIApplication].call_query_action(query=query)
    return GetUserProfileWebResponse.from_result(dto=result)
