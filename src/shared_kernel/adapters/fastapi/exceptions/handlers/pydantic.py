from __future__ import annotations

from fastapi import Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.utils import is_body_allowed_for_status_code
from starlette.exceptions import HTTPException

from src.shared_kernel.adapters.fastapi.exceptions.handlers.base import tracking_headers_from_request
from src.shared_kernel.adapters.fastapi.exceptions.schemas import ExceptionResponse


def request_validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Аналог fastapi.exception_handlers.request_validation_exception_handler в схеме ExceptionResponse.

    Тело стандартного ответа ``{"detail": ...}`` переносится в поле ``details`` (ключ ``detail``).
    """
    payload = ExceptionResponse(
        message='Ошибка валидации входных данных',
        code='REQUEST_VALIDATION_ERROR',
        details=jsonable_encoder(exc.errors()),
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=payload.model_dump(serialize_as_any=True),
        headers=tracking_headers_from_request(request),
    )


def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse | Response:
    """Аналог fastapi.exception_handlers.http_exception_handler в схеме ExceptionResponse.

    Полезная нагрузка ``{"detail": ...}`` переносится в ``details`` (ключ ``detail``).
    """
    exc_headers = dict(exc.headers) if exc.headers is not None else {}
    merged_headers = {**tracking_headers_from_request(request), **exc_headers}
    if not is_body_allowed_for_status_code(exc.status_code):
        return Response(status_code=exc.status_code, headers=merged_headers)
    detail_payload = jsonable_encoder(exc.detail)
    message = exc.detail if isinstance(exc.detail, str) else 'Ошибка запроса'
    payload = ExceptionResponse(
        message=message,
        code='HTTP_EXCEPTION',
        details=detail_payload,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=payload.model_dump(serialize_as_any=True),
        headers=merged_headers,
    )
