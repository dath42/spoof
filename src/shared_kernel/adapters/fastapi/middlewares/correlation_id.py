from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable
from typing import Final

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.domain.exceptions import InvalidDataException


class CorrelationIDMiddleware(BaseHTTPMiddleware):
    """Проставляет correlation_id из заголовка или генерирует UUID и кладёт в ContextVar."""

    CORRELATION_ID_HEADER: Final[str] = 'x-correlation-id'

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        header_value = request.headers.get(self.CORRELATION_ID_HEADER)
        if header_value:
            try:
                correlation_id = uuid.UUID(header_value)
            except ValueError as exc:
                raise InvalidDataException(
                    message=f'{self.CORRELATION_ID_HEADER} должен быть формата UUID',
                    code='CORRELATION_ID_MUST_BE_UUID',
                ) from exc
        else:
            correlation_id = uuid.uuid4()

        request.state.correlation_id = str(correlation_id)

        with correlation_id_scope(correlation_id):
            response = await call_next(request)
            response.headers[self.CORRELATION_ID_HEADER] = str(correlation_id)
            return response
