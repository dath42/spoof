from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.api.web.auth.v1.refresh.response import RefreshTokenResponse
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.actions.refresh_token.command import RefreshTokenCommand
from src.users.application.app import UsersApplication
from src.users.application.repo.dto import GetSessionRepoOutput


refresh_router = APIRouter()


@refresh_router.post(
    path='/refresh',
    name='Обновление токена авторизации Цифрового профиля',
    description='Обновление токена авторизации Цифрового профиля',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def refresh_endpoint(
    app_pool: Annotated[AbstractAppPool, Depends()],
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
) -> RefreshTokenResponse:
    action_result = await app_pool[UsersApplication].call_command_action(
        cmd=RefreshTokenCommand(user_id=session.user_id),
    )
    return RefreshTokenResponse.from_result(obj=action_result)
