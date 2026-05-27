from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from contextvars import ContextVar

from sqlalchemy.ext.asyncio import AsyncSession


_session_ctx: ContextVar[AsyncSession | None] = ContextVar('sqlalchemy_async_session', default=None)


def get_session() -> AsyncSession | None:
    """Текущая сессия из контекстной переменной, если она привязана (UOW или корневой `transaction.use`)."""
    return _session_ctx.get()


@asynccontextmanager
async def bound_session_context(session: AsyncSession) -> AsyncIterator[None]:
    """Привязать сессию к `get_session()` на время блока."""
    token = _session_ctx.set(session)
    try:
        yield
    finally:
        _session_ctx.reset(token)
