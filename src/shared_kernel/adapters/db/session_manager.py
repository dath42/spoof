from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from contextlib import AbstractAsyncContextManager, asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared_kernel.adapters.db.session import get_session
from src.shared_kernel.application.exceptions import EmptySessionException


class AbstractSessionManager(ABC):
    @abstractmethod
    def use_transaction(self, force_rollback: bool = False) -> AbstractAsyncContextManager[AsyncSession]: ...

    @abstractmethod
    def use_session(self) -> AbstractAsyncContextManager[AsyncSession]: ...


class AsyncAlchemySessionManager(AbstractSessionManager):
    @asynccontextmanager
    async def use_transaction(self, force_rollback: bool = False) -> AsyncIterator[AsyncSession]:
        session = self._get_session()
        if session.in_transaction():
            yield session
            if force_rollback:
                await session.rollback()
        else:
            raise EmptySessionException('Транзакция не инициализирована.')

    @asynccontextmanager
    async def use_session(self) -> AsyncIterator[AsyncSession]:
        session = self._get_session()
        yield session

    @staticmethod
    def _get_session() -> AsyncSession:
        if session := get_session():
            return session
        raise EmptySessionException(
            'В контексте отсутствует AsyncSession. Прежде чем использовать, инициализируйте сессию',
        )
