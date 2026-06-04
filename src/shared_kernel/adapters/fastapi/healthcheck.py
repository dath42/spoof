from fastapi.requests import Request
from fastapi.responses import Response
from starlette.status import HTTP_200_OK


async def healthcheck(request: Request) -> Response:
    """Базовый healthcheck для API приложения"""
    return Response(status_code=HTTP_200_OK)
