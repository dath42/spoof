from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from uuid import UUID


_correlation_id_ctx: ContextVar[UUID | None] = ContextVar('correlation_id', default=None)


def get_correlation_id() -> UUID | None:
    """Возвращает correlation id текущего запроса или None вне контекста middleware."""
    # todo: Переделать в задаче https://tracker.yandex.ru/LGS-82
    return _correlation_id_ctx.get()


@contextmanager
def correlation_id_scope(value: UUID) -> Iterator[None]:
    """Временно задаёт correlation id в ContextVar для текущего контекста выполнения."""
    token = _correlation_id_ctx.set(value)
    try:
        yield
    finally:
        _correlation_id_ctx.reset(token)


def get_trace_id() -> str | None:
    return None


def set_trace_id(trace_id: str):
    pass
