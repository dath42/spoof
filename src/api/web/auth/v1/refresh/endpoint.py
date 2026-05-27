from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES
from src.api.web.auth.v1.refresh.response import RefreshTokenResponse


refresh_router = APIRouter()


@refresh_router.post(
    path='/refresh',
    name='Обновление токена авторизации Цифрового профиля',
    description='Обновление токена авторизации Цифрового профиля',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def refresh_endpoint() -> RefreshTokenResponse: ...
