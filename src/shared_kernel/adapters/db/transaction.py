from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.connection import AsyncSQLAlchemyConnection
from src.shared_kernel.adapters.db.session import bound_session_context, get_session


class AbstractTransaction(ABC):
    @abstractmethod
    async def use(self, force_rollback: bool = False) -> AbstractAsyncContextManager[AsyncIterator[AsyncSession]]: ...


class AsyncSQLAlchemyTransaction(AbstractTransaction):
    def __init__(self, connection: AsyncSQLAlchemyConnection):
        self._conn = connection

    @asynccontextmanager
    async def use(self, force_rollback: bool = False) -> AsyncIterator[AsyncSession]:
        if (session := get_session()) is not None:
            if session.in_transaction():
                async with session.begin_nested() as transaction:
                    yield session
                    if force_rollback:
                        await transaction.rollback()
            else:
                async with session.begin() as trans:
                    yield session
                    if force_rollback:
                        await trans.rollback()
        else:
            session = self._conn.session_factory()
            try:
                async with bound_session_context(session), session.begin() as trans:
                    yield session
                    if force_rollback:
                        await trans.rollback()
            finally:
                await session.close()
