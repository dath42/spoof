from abc import ABC, abstractmethod
from contextlib import AbstractAsyncContextManager


class AbstractUnitOfWork(ABC):
    """Абстрактный класс для UnitOfWork"""

    @abstractmethod
    def use(self) -> AbstractAsyncContextManager:
        """Вернуть асинхронный контекстный менеджер (вход — начало единицы работы, выход — фиксация/откат)."""
