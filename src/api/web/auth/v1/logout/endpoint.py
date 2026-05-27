from fastapi import APIRouter, status

from src.api.responses import BASE_EXCEPTIONS_RESPONSES


logout_router = APIRouter()


@logout_router.post(
    path='/logout',
    name='Завершение сессии',
    description='Завершение сессии и очистка токена авторизации.',
    status_code=status.HTTP_200_OK,
    responses=BASE_EXCEPTIONS_RESPONSES,
)
async def logout_endpoint(): ...
