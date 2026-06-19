from __future__ import annotations

from argon2 import PasswordHasher

from src.api.app import APIApplication
from src.api.web.tariffication.adapters.repo import TarifficationForReadAlchemyRepo
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.users.adapters.repo import UsersForReadAlchemyRepo
from src.config import settings
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.shared_kernel.adapters.db.connection import AsyncAlchemyConnection
from src.shared_kernel.adapters.db.session_manager import AsyncAlchemySessionManager
from src.shared_kernel.adapters.db.unit_of_work import AsyncAlchemyUnitOfWork
from src.shared_kernel.application.abstract_logger import AbstractLogger
from src.shared_kernel.application.app import AbstractApplication
from src.tariffication.adapters.outbox.outbox import TarifficationOutbox
from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
    AdditionalTransportExpensesAlchemyRepo,
)
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesAlchemyRepo
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsAlchemyRepo
from src.tariffication.adapters.repositories.users_repo import UsersAlchemyRepo as TarifficationUsersRepo
from src.tariffication.application.app import TarifficationApplication
from src.tariffication.application.config import TarifficationApplicationConfig
from src.users.adapters.outbox.outbox import UsersOutbox
from src.users.adapters.repositories.digital_profile_repo import DigitalProfileRepo
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo, UsersAlchemyRepo
from src.users.application.app import UsersApplication
from src.users.application.config import UsersApplicationConfig


class AppPool(AbstractAppPool):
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
            delivery_rates_repo=DeliveryRatesAlchemyRepo(session_manager=self.session_manager),
            additional_transport_expenses_repo=AdditionalTransportExpensesAlchemyRepo(
                session_manager=self.session_manager,
            ),
            product_groups_repo=ProductGroupsAlchemyRepo(session_manager=self.session_manager),
            outbox=TarifficationOutbox(session_manager=self.session_manager, logger=self.logger),
            config=TarifficationApplicationConfig(
                max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
            ),
            users_repo=TarifficationUsersRepo(session_manager=self.session_manager),
        )
        self.applications[APIApplication] = APIApplication(
            logger=self.logger,
            uow=self.uow,
            tariffication_repo=TarifficationForReadAlchemyRepo(session_manager=self.session_manager),
            tariffication_api_config=TarifficationApiApplicationConfig(
                max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
            ),
            users_repo=UsersForReadAlchemyRepo(session_manager=self.session_manager),
        )
        self.applications[UsersApplication] = UsersApplication(
            config=UsersApplicationConfig(
                admin_default_email=settings.admin_site.admin_default_email,
                admin_default_pass=settings.admin_site.admin_default_pass,
            ),
            logger=self.logger,
            uow=self.uow,
            repo=UsersAlchemyRepo(session_manager=self.session_manager),
            digital_profile_repo=DigitalProfileRepo(
                logger=self.logger,
                is_digital_profile_mock_enabled=settings.users.is_digital_profile_mock_enabled,
                digital_profile_mock_response=settings.users.digital_profile_mock_response,
                base_site_url=settings.users.base_site_url,
                digital_profile_session_timeout=settings.users.digital_profile_session_timeout,
                digital_profile_client_id=settings.users.digital_profile_client_id,
                digital_profile_secret=settings.users.digital_profile_secret,
                digital_profile_result_url=settings.users.digital_profile_result_url,
            ),
            password_hasher_repo=PasswordHasherArgon2Repo(
                password_hasher=PasswordHasher(
                    time_cost=settings.users.hasher_time_cost,
                    memory_cost=settings.users.hasher_memory_cost,
                    parallelism=settings.users.hasher_parallelism,
                    hash_len=settings.users.hasher_hash_len,
                    salt_len=settings.users.hasher_salt_len,
                ),
            ),
            outbox=UsersOutbox(session_manager=self.session_manager, logger=self.logger),
        )

    def __getitem__(self, key: type[AbstractApplication]) -> AbstractApplication:
        return self.applications[key]

    async def startup(self) -> None:
        await self.db.connect()

    async def shutdown(self) -> None:
        await self.db.disconnect()
