from __future__ import annotations

from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.shared_kernel.adapters.exceptions import MiddlewareException
from src.shared_kernel.adapters.fastapi.exceptions.schemas import ExceptionResponse
from src.shared_kernel.adapters.fastapi.middlewares.correlation_id import CorrelationIDMiddleware
from src.shared_kernel.adapters.fastapi.middlewares.trace_id import TraceIDMiddleware
from src.shared_kernel.application.exceptions import (
    ApplicationException,
    PermissionDeniedException,
    UnauthorizedException,
)
from src.shared_kernel.domain.exceptions import (
    AlreadyExistsException,
    BaseDomainException,
    DomainException,
    InvalidDataException,
    NotFoundException,
)


def tracking_headers_from_request(request: Request) -> dict[str, str]:
    headers: dict[str, str] = {}

    cid = getattr(request.state, 'correlation_id', None)
    if isinstance(cid, str) and cid:
        headers[CorrelationIDMiddleware.CORRELATION_ID_HEADER] = cid

    tid = getattr(request.state, 'trace_id', None)
    if isinstance(tid, str):
        headers[TraceIDMiddleware.TRACE_ID_HEADER] = tid
    return headers


def build_exception_to_response(
    request: Request,
    exc: BaseDomainException,
    status_code: int,
) -> JSONResponse:
    payload = ExceptionResponse.from_exception(exc)
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(serialize_as_any=True),
        headers=tracking_headers_from_request(request),
    )


def base_exception_handler(request: Request, exc: BaseDomainException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_500_INTERNAL_SERVER_ERROR)


def unknown_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    payload = ExceptionResponse(
        message=str(exc),
        code='UNKNOWN_EXCEPTION',
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=payload.model_dump(serialize_as_any=True),
        headers=tracking_headers_from_request(request),
    )


def already_exists_exception_handler(request: Request, exc: AlreadyExistsException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_409_CONFLICT)


def not_found_exception_handler(request: Request, exc: NotFoundException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_404_NOT_FOUND)


def invalid_data_exception_handler(request: Request, exc: InvalidDataException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_400_BAD_REQUEST)


def middleware_exception_handler(request: Request, exc: MiddlewareException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_400_BAD_REQUEST)


def application_exception_handler(request: Request, exc: ApplicationException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_400_BAD_REQUEST)


def domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_400_BAD_REQUEST)


def unauthorized_exception_handler(request: Request, exc: UnauthorizedException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_401_UNAUTHORIZED)


def permission_denied_exception_handler(request: Request, exc: PermissionDeniedException) -> JSONResponse:
    return build_exception_to_response(request, exc, status.HTTP_403_FORBIDDEN)
