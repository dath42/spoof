from __future__ import annotations

from collections.abc import Callable

import pytest

from src.shared_kernel.domain.exceptions import AlreadyExistsException, NotFoundException
from src.tariffication.adapters.repositories.users_repo import UsersInMemoryRepo
from src.tariffication.domain.user.services.create_user.argument import CreateUserArgument
from src.tariffication.domain.user.services.create_user.domain_event import UserCreatedDomainEvent
from src.tariffication.domain.user.services.create_user.service import CreateUserDomainService
from src.tariffication.tests.unit.domain.user.services.conftest import (
    CREATE_USER_TEST_EMAIL,
    CREATE_USER_TEST_USER_ID,
)


class TestCreateUserDomainService:
    @pytest.fixture(autouse=True)
    def setup(self, create_user_domain_service: CreateUserDomainService):
        self.service = create_user_domain_service

    @pytest.mark.asyncio
    async def test_execute__valid_argument__creates_user_via_repo(
        self,
        users_in_memory_repo: UsersInMemoryRepo,
        create_user_argument: CreateUserArgument,
    ) -> None:
        # arrange
        argument = create_user_argument

        # act
        await self.service.execute(argument)

        # assert
        assert len(users_in_memory_repo.created_objects) == 1
        repo_output = users_in_memory_repo.created_objects[0]
        assert repo_output.id == argument.id
        assert repo_output.email == argument.email

    @pytest.mark.asyncio
    async def test_execute__valid_argument__returns_domain_result_with_event_and_message(
        self,
        users_in_memory_repo: UsersInMemoryRepo,
        create_user_argument: CreateUserArgument,
    ) -> None:
        # arrange
        argument = create_user_argument

        # act
        domain_result = await self.service.execute(argument)

        # assert
        repo_output = users_in_memory_repo.created_objects[0]
        assert domain_result.data is None
        assert domain_result.message == f'Создан пользователь id={repo_output.id}'
        assert len(domain_result.events) == 1
        assert isinstance(domain_result.events[0], UserCreatedDomainEvent)
        domain_event = domain_result.events[0]
        assert domain_event.email == repo_output.email
        assert domain_event.responsible_person_guid == repo_output.responsible_person_guid

    @pytest.mark.asyncio
    async def test_execute__user_already_exists__raises_already_exists_exception(
        self,
        create_user_domain_service_factory: Callable[..., CreateUserDomainService],
        create_user_argument: CreateUserArgument,
    ) -> None:
        # arrange
        service = create_user_domain_service_factory(is_exists=True)

        # act
        with pytest.raises(AlreadyExistsException) as exc_info:
            await service.execute(create_user_argument)

        # assert
        assert str(exc_info.value) == f'Пользователь с id={CREATE_USER_TEST_USER_ID} уже существует.'
        assert exc_info.value.code == 'USER_NOT_EXISTS'
        assert len(service.repo.created_objects) == 0

    @pytest.mark.asyncio
    async def test_execute__responsible_person_not_exists__raises_not_found_exception(
        self,
        create_user_domain_service_factory: Callable[..., CreateUserDomainService],
        create_user_argument: CreateUserArgument,
    ) -> None:
        # arrange
        service = create_user_domain_service_factory(is_exists_responsible_person=False)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await service.execute(create_user_argument)

        # assert
        assert str(exc_info.value) == f'Ответственное лицо с email={CREATE_USER_TEST_EMAIL} не существует.'
        assert exc_info.value.code == 'RESPONSIBLE_PERSON_EXISTS'
        assert len(service.repo.created_objects) == 0
