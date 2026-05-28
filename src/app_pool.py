from __future__ import annotations

from src.api.app import APIApplication
from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.config import settings
from src.shared_kernel.adapters.db.connection import AsyncAlchemyConnection
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.adapters.db.unit_of_work import AsyncAlchemyUnitOfWork
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.app import AbstractApplication
from src.tariffication.adapters.outbox.outbox import TarifficationOutbox
from src.tariffication.adapters.repositories.alchemy_repo import TarifficationAlchemyRepo
from src.tariffication.application.app import TarifficationApplication
from src.users.adapters.outbox.outbox import UsersOutbox
from src.users.adapters.repositories.users_alchemy_repo import UsersAlchemyRepo
from src.users.application.app import UsersApplication


class AppPool:
    """Контейнер доменных application"""

    def __init__(
        self,
        logger: AbstractLogger,
    ) -> None:
        self.applications: dict[type[AbstractApplication], AbstractApplication] = {}
        self.logger = logger
        self.db = AsyncAlchemyConnection(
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
        self.uow = AsyncAlchemyUnitOfWork(connection=self.db)
        self.session_manager = AsyncAlchemySessionManager()
        self._configure()

    def _configure(self) -> None:
        self._configure_applications()

    def _configure_applications(self) -> None:
        self.applications[TarifficationApplication] = TarifficationApplication(
            logger=self.logger,
            uow=self.uow,
            repo=TarifficationAlchemyRepo(session_manager=self.session_manager),
            outbox=TarifficationOutbox(session_manager=self.session_manager, logger=self.logger),
        )
        self.applications[APIApplication] = APIApplication(
            logger=self.logger,
            uow=self.uow,
            tariffication_repo=TarifficationForReadAlchemyRepo(session_manager=self.session_manager),
        )
        self.applications[UsersApplication] = UsersApplication(
            logger=self.logger,
            uow=self.uow,
            repo=UsersAlchemyRepo(session_manager=self.session_manager),
            outbox=UsersOutbox(session_manager=self.session_manager, logger=self.logger),
        )

    def __getitem__(self, key: type[AbstractApplication]) -> AbstractApplication:
        return self.applications[key]

    async def startup(self) -> None:
        await self.db.connect()

    async def shutdown(self) -> None:
        await self.db.disconnect()
