from __future__ import annotations

from collections.abc import Callable

import pytest

from src.shared_kernel.adapters.db.unit_of_work import AsyncInMemoryUnitOfWork
from src.shared_kernel.adapters.outbox.event_mapper import EventMapper
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.abstract_logger import StubLogger
from src.shared_kernel.application.enums import OutboxEventStatusesEnum
from src.tariffication.adapters.outbox.events.user_created import UserCreatedOutboxEventSchema
from src.tariffication.adapters.repositories.users_repo import UsersInMemoryRepo
from src.tariffication.application.user.actions.create_user.action import CreateUserAction
from src.tariffication.application.user.actions.create_user.command import CreateUserCommand
from src.tariffication.domain.user.services.create_user.domain_event import UserCreatedDomainEvent
from src.tariffication.domain.user.services.create_user.service import CreateUserDomainService


CREATE_USER_ACTION_TEST_USER_ID = 42
CREATE_USER_ACTION_TEST_EMAIL = 'pytest.create_user_action@example.com'


@pytest.fixture
def users_in_memory_repo() -> UsersInMemoryRepo:
    return UsersInMemoryRepo()


@pytest.fixture
def create_user_domain_service(
    users_in_memory_repo: UsersInMemoryRepo,
) -> CreateUserDomainService:
    return CreateUserDomainService(repo=users_in_memory_repo)


@pytest.fixture
def create_user_domain_service_factory() -> Callable[..., CreateUserDomainService]:
    def _factory(
        *,
        is_exists: bool = False,
        is_exists_responsible_person: bool = True,
    ) -> CreateUserDomainService:
        repo = UsersInMemoryRepo()
        repo.is_exists = is_exists
        repo.is_exists_responsible_person = is_exists_responsible_person
        return CreateUserDomainService(repo=repo)

    return _factory


@pytest.fixture
def in_memory_uow() -> AsyncInMemoryUnitOfWork:
    return AsyncInMemoryUnitOfWork()


@pytest.fixture
def stub_logger() -> StubLogger:
    return StubLogger()


@pytest.fixture
def create_user_event_mapper() -> EventMapper:
    mapper = EventMapper()
    mapper.register_event(UserCreatedDomainEvent, [UserCreatedOutboxEventSchema])
    return mapper


@pytest.fixture
def in_memory_outbox(
    stub_logger: StubLogger,
    create_user_event_mapper: EventMapper,
) -> InMemoryOutbox:
    return InMemoryOutbox(
        event_mapper=create_user_event_mapper,
        logger=stub_logger,
        status_for_retrieval=OutboxEventStatusesEnum.NEW,
    )


@pytest.fixture
def create_user_action(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    create_user_domain_service: CreateUserDomainService,
) -> CreateUserAction:
    return CreateUserAction(
        uow=in_memory_uow,
        logger=stub_logger,
        outbox=in_memory_outbox,
        domain_service=create_user_domain_service,
    )


@pytest.fixture
def create_user_action_factory(
    in_memory_uow: AsyncInMemoryUnitOfWork,
    stub_logger: StubLogger,
    in_memory_outbox: InMemoryOutbox,
    create_user_domain_service_factory: Callable[..., CreateUserDomainService],
) -> Callable[..., CreateUserAction]:
    def _factory(
        *,
        is_exists: bool = False,
        is_exists_responsible_person: bool = True,
    ) -> CreateUserAction:
        return CreateUserAction(
            uow=in_memory_uow,
            logger=stub_logger,
            outbox=in_memory_outbox,
            domain_service=create_user_domain_service_factory(
                is_exists=is_exists,
                is_exists_responsible_person=is_exists_responsible_person,
            ),
        )

    return _factory


@pytest.fixture
def create_user_command_factory() -> Callable[..., CreateUserCommand]:
    def _factory(
        *,
        user_id: int = CREATE_USER_ACTION_TEST_USER_ID,
        email: str = CREATE_USER_ACTION_TEST_EMAIL,
    ) -> CreateUserCommand:
        return CreateUserCommand(id=user_id, email=email)

    return _factory


@pytest.fixture
def create_user_command(
    create_user_command_factory: Callable[..., CreateUserCommand],
) -> CreateUserCommand:
    return create_user_command_factory()
