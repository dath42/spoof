from fastapi import APIRouter, Depends, status
from starlette import status as starlette_status

from src.api.responses import (
    HTTP_400_BAD_REQUEST,
    HTTP_422_UNPROCESSABLE_CONTENT,
    HTTP_500_INTERNAL_SERVER_ERROR,
)
from src.api.web.auth.v1.login.request import LoginRequest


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
    input_schema: LoginRequest = Depends(),
): ...
