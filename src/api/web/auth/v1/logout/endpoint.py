from typing import Annotated

from fastapi import APIRouter, Depends, status
from starlette.responses import Response

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.session import get_user_session
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.users.application.actions.logout.command import LogoutCommand
from src.users.application.app import UsersApplication
from src.users.application.repo.dto import GetSessionRepoOutput


logout_router = APIRouter()


@logout_router.post(
    path='/logout',
    name='Завершение сессии',
    description='Завершение сессии и очистка токена авторизации.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def logout_endpoint(
    session: Annotated[GetSessionRepoOutput, Depends(get_user_session)],
    app_pool: Annotated[AbstractAppPool, Depends()],
):
    await app_pool[UsersApplication].call_command_action(
        cmd=LogoutCommand(session_id=session.session_id, user_id=session.user_id),
    )
    return Response(status_code=status.HTTP_200_OK)
