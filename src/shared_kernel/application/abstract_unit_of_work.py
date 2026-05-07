from __future__ import annotations

from abc import ABC, abstractmethod
from contextlib import AbstractAsyncContextManager

from src.shared_kernel.application.session import Session


class AbstractUnitOfWork(ABC):
    """Абстрактный класс для UnitOfWork

    Пример вызова:
    async with self.uow.use_session() as session, self.uow.use_transaction(session):
        await func()

    """

    @abstractmethod
    def use_transaction(self, session: Session) -> AbstractAsyncContextManager:
        """Возвращает асинхронный контекстный менеджер с начатой транзакцией."""

    @abstractmethod
    def use_session(self) -> AbstractAsyncContextManager[Session]:
        """Возвращает асинхронный контекстный менеджер, который инициализирует сессию и управляет ее закрытием"""
