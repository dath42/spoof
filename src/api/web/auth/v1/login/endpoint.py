from typing import Annotated

from fastapi import APIRouter, Depends, status
from starlette import status as starlette_status

from src.api.app_pool import AppPool, get_app_pool
from src.api.responses import (
    HTTP_400_BAD_REQUEST,
    HTTP_422_UNPROCESSABLE_CONTENT,
    HTTP_500_INTERNAL_SERVER_ERROR,
)
from src.api.web.auth.v1.login.request import LoginRequest
from src.api.web.auth.v1.login.response import LoginResponse
from src.users.application.app import UsersApplication


login_router = APIRouter()


@login_router.post(
    path='/',
    name='Авторизация посредством Цифрового профиля',
    description='Получение токена авторизации',
    status_code=status.HTTP_200_OK,
    responses={
        starlette_status.HTTP_400_BAD_REQUEST: HTTP_400_BAD_REQUEST,
        starlette_status.HTTP_422_UNPROCESSABLE_CONTENT: HTTP_422_UNPROCESSABLE_CONTENT,
        starlette_status.HTTP_500_INTERNAL_SERVER_ERROR: HTTP_500_INTERNAL_SERVER_ERROR,
    },
)
async def login_endpoint(
    app_pool: Annotated[AppPool, Depends(get_app_pool)],
    input_schema: LoginRequest = Depends(),
) -> LoginResponse:
    action_result = await app_pool[UsersApplication].call_command_action(cmd=input_schema.to_command())
    return LoginResponse.from_result(obj=action_result)
