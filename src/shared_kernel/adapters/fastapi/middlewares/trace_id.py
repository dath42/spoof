from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Final

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from src.shared_kernel.adapters.context_vars import set_trace_id


class TraceIDMiddleware(BaseHTTPMiddleware):
    """Проставляет trace_id"""

    TRACE_ID_HEADER: Final[str] = 'x-trace-id'

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        # todo: Добавить нормальную реализацию для trace_id https://tracker.yandex.ru/LGS-82
        header_value = request.headers.get(self.TRACE_ID_HEADER)
        trace_id = header_value or ''
        request.state.trace_id = trace_id
        set_trace_id(trace_id)
        response = await call_next(request)
        response.headers[self.TRACE_ID_HEADER] = trace_id
        return response
