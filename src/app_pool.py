from __future__ import annotations

from src.config import settings
from src.shared_kernel.adapters.db.connection import AsyncSQLAlchemyConnection
from src.shared_kernel.adapters.db.transaction import AsyncSQLAlchemyTransaction
from src.shared_kernel.adapters.db.unit_of_work import AsyncSQLAlchemyUnitOfWork
from src.shared_kernel.application.abstract_app import AbstractApplication
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.abstract_unit_of_work import AbstractUnitOfWork


class AppPool:
    """Контейнер доменных application"""

    def __init__(
        self,
        logger: AbstractLogger,
    ) -> None:
        self.applications: dict[type[AbstractApplication], AbstractApplication] = {}
        self.logger = logger
        self.db: AsyncSQLAlchemyConnection = AsyncSQLAlchemyConnection(
            dsn=settings.db.dsn,
            connect_attempts=settings.db.connect_max_attempts,
            wait_min_s=settings.db.retry_wait_min_s,
            wait_max_s=settings.db.retry_wait_max_s,
            wait_multiplier=settings.db.retry_multiplier,
            pool_size=settings.db.pool_size,
            max_overflow=settings.db.max_overflow,
            pool_recycle=settings.db.pool_recycle,
            pool_pre_ping=settings.db.pool_pre_ping,
            pool_timeout=settings.db.pool_timeout,
            echo=settings.db.echo,
        )
        self.transaction: AsyncSQLAlchemyTransaction = AsyncSQLAlchemyTransaction(connection=self.db)
        self.uow: AbstractUnitOfWork = AsyncSQLAlchemyUnitOfWork(connection=self.db)
        self._configure()

    def _configure(self) -> None:
        self._configure_applications()

    def _configure_applications(self) -> None:
        """Здесь: собрать доменные application в `self.applications`."""

    async def startup(self) -> None:
        await self.db.connect()

    async def shutdown(self) -> None:
        await self.db.disconnect()
