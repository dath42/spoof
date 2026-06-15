from __future__ import annotations

from collections.abc import Callable

import pytest

from src.tariffication.adapters.repositories.users_repo import UsersInMemoryRepo
from src.tariffication.domain.user.services.create_user.argument import CreateUserArgument
from src.tariffication.domain.user.services.create_user.service import CreateUserDomainService


CREATE_USER_TEST_USER_ID = 42
CREATE_USER_TEST_EMAIL = 'pytest.create_user_domain_service@example.com'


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
def create_user_argument_factory() -> Callable[..., CreateUserArgument]:
    def _factory(
        *,
        user_id: int = CREATE_USER_TEST_USER_ID,
        email: str = CREATE_USER_TEST_EMAIL,
    ) -> CreateUserArgument:
        return CreateUserArgument(id=user_id, email=email)

    return _factory


@pytest.fixture
def create_user_argument(
    create_user_argument_factory: Callable[..., CreateUserArgument],
) -> CreateUserArgument:
    return create_user_argument_factory()
