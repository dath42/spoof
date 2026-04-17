from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.connection import AsyncSQLAlchemyConnection
from src.shared_kernel.adapters.db.session import bound_session_context
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork


class AsyncSQLAlchemyUnitOfWork(AbstractUnitOfWork):
    """UOW держит сессию в ContextVar и открывает внешнюю транзакцию; вложенные вызовы — `begin_nested`."""

    def __init__(self, connection: AsyncSQLAlchemyConnection) -> None:
        self._conn = connection

    @asynccontextmanager
    async def use(self) -> AsyncIterator[None]:
        session: AsyncSession = self._conn.session_factory()
        async with session, bound_session_context(session), session.begin():
            yield None
