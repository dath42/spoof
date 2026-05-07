from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.connection import AsyncAlchemyConnection
from src.shared_kernel.adapters.db.session import bound_session_context
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork, Session


class AsyncInMemoryUnitOfWork(AbstractUnitOfWork):
    """Минимальный UOW для unit-тестов с in-memory репозиториями (без AsyncSession)."""

    @asynccontextmanager
    async def use_transaction(self, session: Session) -> AsyncIterator[None]:
        yield None

    @asynccontextmanager
    async def use_session(self) -> AsyncIterator[Any]:
        yield None


class AsyncAlchemyUnitOfWork(AbstractUnitOfWork):
    """Реализация Unit of Work поверх SQLAlchemy AsyncSession.

    ``use_session`` создаёт сессию через фабрику соединения, на время блока
    привязывает её к контекстной переменной (см. ``bound_session_context`` /
    ``get_session``) и гарантированно закрывает сессию при выходе.

    ``use_transaction`` оборачивает переданную сессию в транзакцию
    (``session.begin()``), чтобы несколько операций выполнялись атомарно.
    """

    def __init__(self, connection: AsyncAlchemyConnection) -> None:
        self._conn = connection

    @asynccontextmanager
    async def use_transaction(self, session: Session) -> AsyncIterator[None]:
        async with session, session.begin():
            yield None

    @asynccontextmanager
    async def use_session(self) -> AsyncIterator[AsyncSession]:
        session = self._conn.session_factory()
        async with bound_session_context(session):
            try:
                yield session
            finally:
                await session.close()
