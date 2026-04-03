from fastapi import Request, status
from fastapi.responses import JSONResponse


def unknown_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={'message': str(exc)},
    )
