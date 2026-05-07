from __future__ import annotations

import uuid
from collections.abc import Awaitable, Callable
from typing import Final

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from src.shared_kernel.adapters.context_vars import correlation_id_scope


class CorrelationIDMiddleware(BaseHTTPMiddleware):
    """Проставляет correlation_id из заголовка или генерирует UUID и кладёт в ContextVar."""

    CORRELATION_ID_HEADER: Final[str] = 'x-correlation-id'

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        header_value = request.headers.get(self.CORRELATION_ID_HEADER)
        if header_value is not None:
            stripped = header_value.strip()
            if stripped:
                try:
                    correlation_id = uuid.UUID(stripped)
                except ValueError:
                    # TODO: Доработать в https://tracker.yandex.ru/LGS-80
                    return JSONResponse(
                        status_code=400,
                        content={'detail': 'x-correlation-id должен быть UUID'},
                    )
            else:
                correlation_id = uuid.uuid4()
        else:
            correlation_id = uuid.uuid4()

        with correlation_id_scope(correlation_id):
            response = await call_next(request)
            response.headers[self.CORRELATION_ID_HEADER] = str(correlation_id)
            return response
