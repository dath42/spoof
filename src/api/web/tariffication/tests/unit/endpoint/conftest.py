from uuid import UUID, uuid4

import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient

from src.api.app import APIApplication
from src.api.web.tariffication.adapters.repo import TarifficationForReadInMemoryRepo
from src.api.web.tariffication.application.config import TarifficationApiApplicationConfig
from src.api.web.users.adapters.repo import UsersForReadInMemoryRepo
from src.app_pool import AppPool
from src.config import settings
from src.main import fastapi_app
from src.shared_kernel.adapters.app_pool import AbstractAppPool
from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import OutboxEventStatusesEnum
from src.tariffication.adapters.outbox.event_mapper import event_mapper as tariffication_event_mapper
from src.tariffication.adapters.repositories.additional_transport_expenses_repo import (
    AdditionalTransportExpensesInMemoryRepo,
)
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.adapters.repositories.product_groups_repo import ProductGroupsInMemoryRepo
from src.tariffication.adapters.repositories.users_repo import UsersInMemoryRepo as TarifficationUsersInMemoryRepo
from src.tariffication.application.app import TarifficationApplication
from src.tariffication.application.config import TarifficationApplicationConfig
from src.users.adapters.outbox.event_mapper import event_mapper as users_event_mapper
from src.users.adapters.repositories.digital_profile_repo import DigitalProfileInMemoryRepo
from src.users.adapters.repositories.users_alchemy_repo import PasswordHasherArgon2Repo, UsersInMemoryRepo
from src.users.application.app import UsersApplication
from src.users.application.config import UsersApplicationConfig
from src.users.application.repo.dto import GetSessionRepoOutput
from src.users.domain.roles import RoleEnum, user_roles


@pytest.fixture
def tariffication_for_read_repo():
    repo = TarifficationForReadInMemoryRepo()
    yield repo
    repo.nomenclature_parents.clear()
    repo.nomenclatures_by_parent.clear()
    repo.additional_transport_expenses_parents.clear()
    repo.additional_transport_expenses_by_parent.clear()
    repo.vehicle_types.clear()
    repo.cartographic_polygon_dto_list.clear()
    repo.cartographic_polygons.clear()
    repo.product_groups.clear()
    repo.delivery_rates.clear()
    repo.checkpoints.clear()
    repo.delivery_rate_details.clear()
    repo.checkpoints.clear()


@pytest.fixture
def users_for_read_repo():
    repo = UsersForReadInMemoryRepo()
    yield repo
    repo.objects.clear()


@pytest.fixture
def users_repo():
    repo = UsersInMemoryRepo()
    yield repo
    repo.users.clear()
    repo.sessions.clear()


@pytest.fixture
def product_groups_repo():
    repo = ProductGroupsInMemoryRepo()
    yield repo
    repo.objects.clear()
    repo.nomenclatures.clear()
    repo.parents.clear()


@pytest.fixture
def delivery_rates_repo():
    repo = DeliveryRatesInMemoryRepo()
    yield repo
    repo.created_objects.clear()
    repo.updated_objects.clear()


@pytest.fixture
def digital_profile_repo():
    repo = DigitalProfileInMemoryRepo()
    yield repo
    repo.objects.clear()


@pytest.fixture
def additional_transport_expenses_repo():
    repo = AdditionalTransportExpensesInMemoryRepo()
    yield repo
    repo.created_objects.clear()
    repo.created_parents.clear()


@pytest.fixture
def tariffication_users_repo():
    repo = TarifficationUsersInMemoryRepo()
    yield repo
    repo.created_objects.clear()


@pytest.fixture
def in_memory_session_token_key_factory(users_repo):
    def _factory(
        user_id: int = 1,
        session_id: int = 1,
        user_email: str = 'test_user@logistics.ru',
        user_role: RoleEnum = RoleEnum.admin,
    ) -> UUID:
        session_token = uuid4()
        users_repo.sessions[session_token] = GetSessionRepoOutput(
            session_id=session_id,
            user_id=user_id,
            user_role=user_role,
            email=user_email,
            permissions=user_roles.get(user_role.value.lower()),
            full_name='Иванов Иван Иванович',
            tn_id=uuid4(),
        )
        return session_token

    return _factory


@pytest.fixture
def test_client(
    tariffication_for_read_repo,
    digital_profile_repo,
    users_for_read_repo,
    users_repo,
    delivery_rates_repo,
    product_groups_repo,
    additional_transport_expenses_repo,
    tariffication_users_repo,
) -> TestClient:
    logger = StubLogger()
    api_app = APIApplication(
        logger=logger,
        uow=AsyncInMemoryUnitOfWork(),
        tariffication_repo=tariffication_for_read_repo,
        users_repo=users_for_read_repo,
        tariffication_api_config=TarifficationApiApplicationConfig(
            max_nesting_depth=settings.tariffication_dictionaries.max_nesting_depth,
        ),
    )
    users_app = UsersApplication(
        config=UsersApplicationConfig(
            admin_default_email=settings.admin_site.admin_default_email,
            admin_default_pass=settings.admin_site.admin_default_pass,
        ),
        logger=logger,
        uow=AsyncInMemoryUnitOfWork(),
        repo=users_repo,
        digital_profile_repo=digital_profile_repo,
        password_hasher_repo=PasswordHasherArgon2Repo(
            password_hasher=PasswordHasher(
                time_cost=settings.users.hasher_time_cost,
                memory_cost=settings.users.hasher_memory_cost,
                parallelism=settings.users.hasher_parallelism,
                hash_len=settings.users.hasher_hash_len,
                salt_len=settings.users.hasher_salt_len,
            ),
        ),
        outbox=InMemoryOutbox(
            event_mapper=users_event_mapper,
            logger=logger,
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        ),
    )
    tariffication_app = TarifficationApplication(
        logger=logger,
        uow=AsyncInMemoryUnitOfWork(),
        outbox=InMemoryOutbox(
            event_mapper=tariffication_event_mapper,
            logger=logger,
            status_for_retrieval=OutboxEventStatusesEnum.NEW,
        ),
        additional_transport_expenses_repo=additional_transport_expenses_repo,
        delivery_rates_repo=delivery_rates_repo,
        product_groups_repo=product_groups_repo,
        config=TarifficationApplicationConfig(max_nesting_depth=3),
        users_repo=tariffication_users_repo,
    )
    test_app_pool = AppPool(logger=logger)
    test_app_pool.applications[APIApplication] = api_app
    test_app_pool.applications[UsersApplication] = users_app
    test_app_pool.applications[TarifficationApplication] = tariffication_app
    fastapi_app.dependency_overrides[AbstractAppPool] = lambda: test_app_pool

    return TestClient(fastapi_app, raise_server_exceptions=False)
